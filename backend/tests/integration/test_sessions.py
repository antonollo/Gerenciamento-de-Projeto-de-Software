"""Testes de integração do ciclo de vida e entrada em sessões de aula."""

from fastapi.testclient import TestClient

from app.connections.database.session import get_session_factory
from app.core.config.settings import get_settings
from app.security.permissions.rbac import get_auth_provider
from app.services.auth_service import seed_professor
from app.utils.codes import JOIN_CODE_ALPHABET


def _auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _create_professor_and_login(
    client: TestClient,
    email: str,
    password: str = "SenhaDocente123",
) -> str:
    auth_provider = get_auth_provider(get_settings())
    with get_session_factory()() as db:
        seed_professor(db, auth_provider, email=email, password=password)

    login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login.status_code == 200
    return login.json()["access_token"]


def _register_student_and_login(
    client: TestClient,
    email: str,
    password: str = "SenhaAluno123",
) -> str:
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password},
    )
    assert reg.status_code == 201

    login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login.status_code == 200
    return login.json()["access_token"]


def test_professor_creates_and_lists_only_own_sessions(
    test_client: TestClient,
) -> None:
    """Professor cria sessões com `join_code` único e lista apenas as suas (mais recente primeiro)."""
    prof1_token = _create_professor_and_login(test_client, "prof1@utfpr.edu.br")
    prof2_token = _create_professor_and_login(test_client, "prof2@utfpr.edu.br")

    s1 = test_client.post(
        "/api/v1/sessions",
        json={"title": "  Aula 01 - Arquitetura  "},
        headers=_auth_header(prof1_token),
    )
    assert s1.status_code == 201
    s1_data = s1.json()
    assert s1_data["title"] == "Aula 01 - Arquitetura"
    assert s1_data["is_active"] is True
    assert s1_data["closed_at"] is None
    assert len(s1_data["join_code"]) == 6
    assert all(ch in JOIN_CODE_ALPHABET for ch in s1_data["join_code"])

    s2 = test_client.post(
        "/api/v1/sessions",
        json={"title": "Aula 02 - Testes"},
        headers=_auth_header(prof1_token),
    )
    assert s2.status_code == 201
    assert s2.json()["join_code"] != s1_data["join_code"]

    other = test_client.post(
        "/api/v1/sessions",
        json={"title": "Aula de Outro Professor"},
        headers=_auth_header(prof2_token),
    )
    assert other.status_code == 201

    listed = test_client.get("/api/v1/sessions", headers=_auth_header(prof1_token))
    assert listed.status_code == 200
    titles = [item["title"] for item in listed.json()]
    assert titles == ["Aula 02 - Testes", "Aula 01 - Arquitetura"]


def test_create_session_rejects_student_unauthenticated_and_blank_title(
    test_client: TestClient,
) -> None:
    """Criação de sessão exige papel `professor` e título válido."""
    prof_token = _create_professor_and_login(test_client, "prof@utfpr.edu.br")
    student_token = _register_student_and_login(
        test_client,
        "aluno@alunos.utfpr.edu.br",
    )

    unauth = test_client.post("/api/v1/sessions", json={"title": "Aula Sem Token"})
    assert unauth.status_code == 401

    as_student = test_client.post(
        "/api/v1/sessions",
        json={"title": "Tentativa de Aluno"},
        headers=_auth_header(student_token),
    )
    assert as_student.status_code == 403

    student_list = test_client.get(
        "/api/v1/sessions",
        headers=_auth_header(student_token),
    )
    assert student_list.status_code == 403

    blank_title = test_client.post(
        "/api/v1/sessions",
        json={"title": "   "},
        headers=_auth_header(prof_token),
    )
    assert blank_title.status_code == 422


def test_student_joins_active_session_with_normalized_code(
    test_client: TestClient,
) -> None:
    """Estudante autenticado entra na sessão ativa mesmo enviando código em minúsculas."""
    prof_token = _create_professor_and_login(test_client, "prof@utfpr.edu.br")
    student_token = _register_student_and_login(
        test_client,
        "aluno@alunos.utfpr.edu.br",
    )

    created = test_client.post(
        "/api/v1/sessions",
        json={"title": "Engenharia de Software"},
        headers=_auth_header(prof_token),
    )
    assert created.status_code == 201
    join_code = created.json()["join_code"]

    # Sem autenticação -> 401
    unauth = test_client.get(f"/api/v1/sessions/join/{join_code}")
    assert unauth.status_code == 401

    # Código em minúsculas com espaços nas pontas -> normalizado e aceito (200)
    joined = test_client.get(
        f"/api/v1/sessions/join/ {join_code.lower()} ",
        headers=_auth_header(student_token),
    )
    assert joined.status_code == 200
    payload = joined.json()
    assert payload["id"] == created.json()["id"]
    assert payload["title"] == "Engenharia de Software"
    assert payload["join_code"] == join_code
    assert payload["is_active"] is True

    # Código inexistente -> 404
    missing = test_client.get(
        "/api/v1/sessions/join/ZZZZ99",
        headers=_auth_header(student_token),
    )
    assert missing.status_code == 404


def test_close_session_ownership_idempotency_and_410_gone_on_join(
    test_client: TestClient,
) -> None:
    """Somente o professor dono encerra a sessão; encerrada retorna 410 Gone no join."""
    prof1_token = _create_professor_and_login(test_client, "prof1@utfpr.edu.br")
    prof2_token = _create_professor_and_login(test_client, "prof2@utfpr.edu.br")
    student_token = _register_student_and_login(
        test_client,
        "aluno@alunos.utfpr.edu.br",
    )

    created = test_client.post(
        "/api/v1/sessions",
        json={"title": "Banco de Dados II"},
        headers=_auth_header(prof1_token),
    )
    assert created.status_code == 201
    session_id = created.json()["id"]
    join_code = created.json()["join_code"]

    # Estudante tentando encerrar -> 403
    as_student = test_client.patch(
        f"/api/v1/sessions/{session_id}/close",
        headers=_auth_header(student_token),
    )
    assert as_student.status_code == 403

    # Outro professor tentando encerrar -> 403
    as_other_prof = test_client.patch(
        f"/api/v1/sessions/{session_id}/close",
        headers=_auth_header(prof2_token),
    )
    assert as_other_prof.status_code == 403

    # Sessão inexistente -> 404
    missing = test_client.patch(
        "/api/v1/sessions/999999/close",
        headers=_auth_header(prof1_token),
    )
    assert missing.status_code == 404

    # Professor proprietário encerra -> 200 com is_active=False e closed_at preenchido
    closed = test_client.patch(
        f"/api/v1/sessions/{session_id}/close",
        headers=_auth_header(prof1_token),
    )
    assert closed.status_code == 200
    closed_data = closed.json()
    assert closed_data["is_active"] is False
    assert closed_data["closed_at"] is not None

    # Encerrar novamente preserva o closed_at original
    closed_again = test_client.patch(
        f"/api/v1/sessions/{session_id}/close",
        headers=_auth_header(prof1_token),
    )
    assert closed_again.status_code == 200
    assert closed_again.json()["closed_at"] == closed_data["closed_at"]

    # Entrada na sessão encerrada -> 410 Gone
    join_closed = test_client.get(
        f"/api/v1/sessions/join/{join_code}",
        headers=_auth_header(student_token),
    )
    assert join_closed.status_code == 410
