"""Testes de integração dos endpoints de autenticação e provisionamento docente."""

from fastapi.testclient import TestClient
import pytest

from app.connections.database.session import get_session_factory
from app.core.config.settings import get_settings
from app.security.permissions.rbac import get_auth_provider
from app.services.auth_service import (
    InvalidInstitutionalDomainError,
    WeakPasswordError,
    seed_professor,
)


def _seed_professor_in_test_db(email: str, password: str) -> tuple[int, bool]:
    """Helper de teste para provisionar um professor no SQLite temporário."""
    auth_provider = get_auth_provider(get_settings())
    session_factory = get_session_factory()
    with session_factory() as db:
        professor, created = seed_professor(
            db,
            auth_provider,
            email=email,
            password=password,
        )
        return professor.id, created


def test_register_student_success(test_client: TestClient) -> None:
    """Auto-cadastro com `@alunos.utfpr.edu.br` cria estudante sem expor senha."""
    response = test_client.post(
        "/api/v1/auth/register",
        json={
            "email": "Maria.Silva@alunos.utfpr.edu.br",
            "password": "SenhaForte123",
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert isinstance(payload["id"], int)
    assert payload["email"] == "maria.silva@alunos.utfpr.edu.br"
    assert payload["role"] == "student"
    assert "password_hash" not in payload
    assert "password" not in payload


@pytest.mark.parametrize(
    "email",
    [
        "usuario@gmail.com",
        "invasor@alunos.utfpr.edu.br.evil.com",
        "docente@utfpr.edu.br",
    ],
)
def test_register_rejects_non_student_institutional_domains(
    test_client: TestClient,
    email: str,
) -> None:
    """Cadastro público deve rejeitar domínios fora de `@alunos.utfpr.edu.br`."""
    response = test_client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "SenhaForte123"},
    )
    assert response.status_code == 422


def test_register_rejects_short_password(test_client: TestClient) -> None:
    """Senha com menos de 8 caracteres deve ser rejeitada com 422."""
    response = test_client.post(
        "/api/v1/auth/register",
        json={"email": "curta@alunos.utfpr.edu.br", "password": "1234567"},
    )
    assert response.status_code == 422


def test_register_rejects_privilege_escalation_role_field(
    test_client: TestClient,
) -> None:
    """Enviar `role: professor` no auto-cadastro deve ser rejeitado com 422."""
    response = test_client.post(
        "/api/v1/auth/register",
        json={
            "email": "esperto@alunos.utfpr.edu.br",
            "password": "SenhaForte123",
            "role": "professor",
        },
    )
    assert response.status_code == 422


def test_register_rejects_duplicate_email(test_client: TestClient) -> None:
    """Cadastro duplicado do mesmo e-mail (mesmo mudando caixa) deve retornar 409."""
    first = test_client.post(
        "/api/v1/auth/register",
        json={"email": "aluno@alunos.utfpr.edu.br", "password": "SenhaForte123"},
    )
    assert first.status_code == 201

    duplicate = test_client.post(
        "/api/v1/auth/register",
        json={"email": "ALUNO@alunos.utfpr.edu.br", "password": "OutraSenha123"},
    )
    assert duplicate.status_code == 409


def test_login_and_me_flow_for_student_and_professor(test_client: TestClient) -> None:
    """Estudante cadastrado e professor provisionado conseguem logar e consultar `/me`."""
    reg = test_client.post(
        "/api/v1/auth/register",
        json={"email": "joao@alunos.utfpr.edu.br", "password": "SenhaForte123"},
    )
    assert reg.status_code == 201

    prof_id, created = _seed_professor_in_test_db(
        "docente@utfpr.edu.br",
        "SenhaDocente123",
    )
    assert created is True

    # Idempotência do seed docente
    prof_id_again, created_again = _seed_professor_in_test_db(
        "docente@utfpr.edu.br",
        "SenhaDocente123",
    )
    assert created_again is False
    assert prof_id_again == prof_id

    # Login estudante
    student_login = test_client.post(
        "/api/v1/auth/login",
        json={"email": "joao@alunos.utfpr.edu.br", "password": "SenhaForte123"},
    )
    assert student_login.status_code == 200
    student_data = student_login.json()
    assert student_data["token_type"] == "bearer"
    assert student_data["user"]["role"] == "student"

    me_student = test_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {student_data['access_token']}"},
    )
    assert me_student.status_code == 200
    assert me_student.json()["email"] == "joao@alunos.utfpr.edu.br"

    # Login professor
    prof_login = test_client.post(
        "/api/v1/auth/login",
        json={"email": "docente@utfpr.edu.br", "password": "SenhaDocente123"},
    )
    assert prof_login.status_code == 200
    prof_data = prof_login.json()
    assert prof_data["user"]["role"] == "professor"

    me_prof = test_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {prof_data['access_token']}"},
    )
    assert me_prof.status_code == 200
    assert me_prof.json()["role"] == "professor"


def test_login_invalid_credentials_return_same_generic_401(
    test_client: TestClient,
) -> None:
    """Senha incorreta e e-mail inexistente devem devolver 401 com a mesma mensagem."""
    test_client.post(
        "/api/v1/auth/register",
        json={"email": "ana@alunos.utfpr.edu.br", "password": "SenhaForte123"},
    )

    wrong_password = test_client.post(
        "/api/v1/auth/login",
        json={"email": "ana@alunos.utfpr.edu.br", "password": "SenhaErrada999"},
    )
    unknown_email = test_client.post(
        "/api/v1/auth/login",
        json={"email": "naoexiste@alunos.utfpr.edu.br", "password": "SenhaErrada999"},
    )

    assert wrong_password.status_code == 401
    assert unknown_email.status_code == 401
    assert wrong_password.json()["detail"] == unknown_email.json()["detail"]


def test_me_requires_valid_bearer_token(test_client: TestClient) -> None:
    """`/api/v1/auth/me` deve retornar 401 sem token ou com token inválido."""
    no_token = test_client.get("/api/v1/auth/me")
    assert no_token.status_code == 401

    invalid_token = test_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer token-invalido"},
    )
    assert invalid_token.status_code == 401


def test_seed_professor_validates_domain_and_password(test_client: TestClient) -> None:
    """Seed docente deve recusar e-mail não `@utfpr.edu.br` e senha curta."""
    with pytest.raises(InvalidInstitutionalDomainError):
        _seed_professor_in_test_db("aluno@alunos.utfpr.edu.br", "SenhaDocente123")

    with pytest.raises(WeakPasswordError):
        _seed_professor_in_test_db("docente@utfpr.edu.br", "curta")
