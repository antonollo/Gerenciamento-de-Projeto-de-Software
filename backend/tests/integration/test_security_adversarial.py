"""Testes adversariais de segurança, autenticação, RBAC e não-vazamento de credenciais."""

import base64
from datetime import UTC, datetime, timedelta
import json
from typing import Any

from fastapi.testclient import TestClient
import jwt
import pytest

from app.connections.database.session import get_session_factory
from app.core.config.settings import get_settings
from app.models.user import User, UserRole
from app.security.permissions.rbac import get_auth_provider
from app.services.auth_service import seed_professor
from sqlalchemy import select


def _auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _seed_professor_and_login(
    client: TestClient,
    email: str,
    password: str = "SenhaDocenteForte!99",
) -> tuple[int, str]:
    auth_provider = get_auth_provider(get_settings())
    with get_session_factory()() as db:
        prof, _ = seed_professor(db, auth_provider, email=email, password=password)
        prof_id = prof.id

    resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200
    return prof_id, resp.json()["access_token"]


def _register_student_and_login(
    client: TestClient,
    email: str,
    password: str = "SenhaEstudanteForte!88",
) -> tuple[int, str]:
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password},
    )
    assert reg.status_code == 201
    student_id = reg.json()["id"]

    resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200
    return student_id, resp.json()["access_token"]


def _tamper_jwt_payload(token: str, overrides: dict[str, Any]) -> str:
    """Altera claims do payload de um JWT mantendo a assinatura original (adulteração)."""
    header_b64, payload_b64, signature_b64 = token.split(".")
    padding = "=" * (-len(payload_b64) % 4)
    payload = json.loads(base64.urlsafe_b64decode(payload_b64 + padding))
    payload.update(overrides)
    new_payload_b64 = (
        base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode())
        .decode()
        .rstrip("=")
    )
    return f"{header_b64}.{new_payload_b64}.{signature_b64}"


def _collect_all_keys(obj: Any) -> set[str]:
    """Coleta recursivamente todas as chaves de dicionários presentes em um payload JSON."""
    keys: set[str] = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            keys.add(str(k))
            keys.update(_collect_all_keys(v))
    elif isinstance(obj, list):
        for item in obj:
            keys.update(_collect_all_keys(item))
    return keys


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        ("GET", "/api/v1/auth/me", None),
        ("POST", "/api/v1/sessions", {"title": "Sessão Sem Token"}),
        ("GET", "/api/v1/sessions", None),
        ("GET", "/api/v1/sessions/join/ABC234", None),
        ("PATCH", "/api/v1/sessions/1/close", None),
        ("POST", "/api/v1/sessions/1/questions", {"content": "Dúvida sem token válido"}),
        ("GET", "/api/v1/sessions/1/questions", None),
        ("POST", "/api/v1/sessions/1/questions/1/vote", None),
        ("PATCH", "/api/v1/sessions/1/questions/1/status", {"status": "visualizada"}),
    ],
)
def test_protected_endpoints_reject_missing_or_malformed_auth_headers_with_401(
    test_client: TestClient,
    method: str,
    path: str,
    body: dict[str, Any] | None,
) -> None:
    """Toda rota protegida deve responder 401 sem token ou com esquema não-Bearer."""
    no_header = test_client.request(method, path, json=body)
    assert no_header.status_code == 401
    assert no_header.headers.get("WWW-Authenticate") == "Bearer"

    basic_scheme = test_client.request(
        method,
        path,
        json=body,
        headers={"Authorization": "Basic dXNlcjpwYXNz"},
    )
    assert basic_scheme.status_code == 401

    empty_bearer = test_client.request(
        method,
        path,
        json=body,
        headers={"Authorization": "Bearer "},
    )
    assert empty_bearer.status_code == 401


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        ("GET", "/api/v1/auth/me", None),
        ("POST", "/api/v1/sessions", {"title": "Sessão Com Token Inválido"}),
        ("GET", "/api/v1/sessions", None),
        ("GET", "/api/v1/sessions/join/ABC234", None),
        ("PATCH", "/api/v1/sessions/1/close", None),
        ("POST", "/api/v1/sessions/1/questions", {"content": "Dúvida com token inválido"}),
        ("GET", "/api/v1/sessions/1/questions", None),
        ("POST", "/api/v1/sessions/1/questions/1/vote", None),
        ("PATCH", "/api/v1/sessions/1/questions/1/status", {"status": "visualizada"}),
    ],
)
def test_protected_endpoints_reject_expired_tampered_wrong_secret_alg_none_and_ghost_tokens(
    test_client: TestClient,
    method: str,
    path: str,
    body: dict[str, Any] | None,
) -> None:
    """Tokens expirados, adulterados, com segredo externo, alg=none ou usuário inexistente retornam 401."""
    prof_id, valid_token = _seed_professor_and_login(
        test_client,
        "seguranca.prof@utfpr.edu.br",
    )
    settings = get_settings()
    auth_provider = get_auth_provider(settings)

    expired_token = auth_provider.create_access_token(
        user_id=prof_id,
        email="seguranca.prof@utfpr.edu.br",
        role=UserRole.PROFESSOR,
        expires_delta=timedelta(seconds=-10),
    )

    tampered_payload_token = _tamper_jwt_payload(
        valid_token,
        {"sub": "9999", "role": "professor"},
    )

    corrupted_signature_token = valid_token[:-4] + (
        "AAAA" if not valid_token.endswith("AAAA") else "BBBB"
    )

    wrong_secret_token = jwt.encode(
        {
            "sub": str(prof_id),
            "email": "seguranca.prof@utfpr.edu.br",
            "role": "professor",
            "iat": int(datetime.now(UTC).timestamp()),
            "exp": int((datetime.now(UTC) + timedelta(minutes=30)).timestamp()),
        },
        "outro-segredo-completamente-diferente-32c",
        algorithm="HS256",
    )

    alg_none_token = jwt.encode(
        {
            "sub": str(prof_id),
            "email": "seguranca.prof@utfpr.edu.br",
            "role": "professor",
            "exp": int((datetime.now(UTC) + timedelta(minutes=30)).timestamp()),
        },
        "",
        algorithm="none",
    )

    ghost_user_token = auth_provider.create_access_token(
        user_id=999999,
        email="fantasma@utfpr.edu.br",
        role=UserRole.PROFESSOR,
    )

    for bad_token in (
        expired_token,
        tampered_payload_token,
        corrupted_signature_token,
        wrong_secret_token,
        alg_none_token,
        ghost_user_token,
    ):
        resp = test_client.request(
            method,
            path,
            json=body,
            headers=_auth_header(bad_token),
        )
        assert resp.status_code == 401


def test_student_cannot_create_list_or_close_sessions_even_with_forged_role_claim(
    test_client: TestClient,
) -> None:
    """Estudante recebe 403 ao tentar criar, listar ou encerrar sessão (mesmo com claim role adulterada)."""
    _, prof_token = _seed_professor_and_login(test_client, "prof.titular@utfpr.edu.br")
    student_id, student_token = _register_student_and_login(
        test_client,
        "aluno.comum@alunos.utfpr.edu.br",
    )

    created = test_client.post(
        "/api/v1/sessions",
        json={"title": "Aula Protegida de Redes"},
        headers=_auth_header(prof_token),
    )
    assert created.status_code == 201
    session_id = created.json()["id"]

    # Estudante tentando criar sessão -> 403
    create_attempt = test_client.post(
        "/api/v1/sessions",
        json={"title": "Sessão Pirata"},
        headers=_auth_header(student_token),
    )
    assert create_attempt.status_code == 403

    # Estudante tentando listar sessões docentes -> 403
    list_attempt = test_client.get(
        "/api/v1/sessions",
        headers=_auth_header(student_token),
    )
    assert list_attempt.status_code == 403

    # Estudante tentando encerrar sessão existente -> 403
    close_attempt = test_client.patch(
        f"/api/v1/sessions/{session_id}/close",
        headers=_auth_header(student_token),
    )
    assert close_attempt.status_code == 403

    # Defesa em profundidade: mesmo que um token fosse emitido com role="professor"
    # para o ID de um estudante, o banco continua sendo a fonte da verdade -> 403
    auth_provider = get_auth_provider(get_settings())
    mismatched_role_token = auth_provider.create_access_token(
        user_id=student_id,
        email="aluno.comum@alunos.utfpr.edu.br",
        role=UserRole.PROFESSOR,
    )
    forged_create = test_client.post(
        "/api/v1/sessions",
        json={"title": "Tentativa com Claim Divergente"},
        headers=_auth_header(mismatched_role_token),
    )
    assert forged_create.status_code == 403

    # Confirma que apenas a sessão legítima do professor existe e segue ativa
    prof_sessions = test_client.get(
        "/api/v1/sessions",
        headers=_auth_header(prof_token),
    )
    assert prof_sessions.status_code == 200
    sessions_list = prof_sessions.json()
    assert len(sessions_list) == 1
    assert sessions_list[0]["id"] == session_id
    assert sessions_list[0]["is_active"] is True
    assert sessions_list[0]["closed_at"] is None


def test_professor_cannot_close_or_list_another_professors_session(
    test_client: TestClient,
) -> None:
    """Professor B recebe 403 ao tentar encerrar sessão do Professor A e a sessão segue ativa."""
    _, prof_a_token = _seed_professor_and_login(test_client, "profa@utfpr.edu.br")
    _, prof_b_token = _seed_professor_and_login(test_client, "profb@utfpr.edu.br")
    _, student_token = _register_student_and_login(
        test_client,
        "estudante@alunos.utfpr.edu.br",
    )

    created = test_client.post(
        "/api/v1/sessions",
        json={"title": "Gerenciamento de Projeto de Software"},
        headers=_auth_header(prof_a_token),
    )
    assert created.status_code == 201
    session_id = created.json()["id"]
    join_code = created.json()["join_code"]

    # Professor B não enxerga a sessão do Professor A na listagem própria
    prof_b_list = test_client.get(
        "/api/v1/sessions",
        headers=_auth_header(prof_b_token),
    )
    assert prof_b_list.status_code == 200
    assert prof_b_list.json() == []

    # Professor B tenta encerrar a sessão do Professor A -> 403 Forbidden
    forbidden_close = test_client.patch(
        f"/api/v1/sessions/{session_id}/close",
        headers=_auth_header(prof_b_token),
    )
    assert forbidden_close.status_code == 403

    # A sessão permanece ativa para os estudantes entrarem
    student_join = test_client.get(
        f"/api/v1/sessions/join/{join_code}",
        headers=_auth_header(student_token),
    )
    assert student_join.status_code == 200
    assert student_join.json()["is_active"] is True


@pytest.mark.parametrize(
    "malicious_payload",
    [
        {
            "email": "invasor@alunos.utfpr.edu.br",
            "password": "SenhaForte123",
            "role": "professor",
        },
        {
            "email": "invasor2@alunos.utfpr.edu.br",
            "password": "SenhaForte123",
            "role": "student",
        },
        {
            "email": "docente.falso@utfpr.edu.br",
            "password": "SenhaForte123",
            "role": "professor",
        },
        {
            "email": "invasor3@alunos.utfpr.edu.br",
            "password": "SenhaForte123",
            "is_admin": True,
        },
        {
            "email": "invasor4@alunos.utfpr.edu.br",
            "password": "SenhaForte123",
            "password_hash": "hash-injetado",
        },
    ],
)
def test_register_blocks_role_and_mass_assignment_injection_without_persisting_user(
    test_client: TestClient,
    malicious_payload: dict[str, Any],
) -> None:
    """Injeção de `role=professor` ou campos extras no cadastro retorna 422 e não cria registro."""
    resp = test_client.post("/api/v1/auth/register", json=malicious_payload)
    assert resp.status_code == 422

    target_email = malicious_payload["email"].strip().lower()
    with get_session_factory()() as db:
        persisted = db.scalar(select(User).where(User.email == target_email))
        assert persisted is None


def test_no_endpoint_ever_exposes_password_or_password_hash(
    test_client: TestClient,
) -> None:
    """Nenhuma resposta HTTP (sucesso ou erro) expõe `password_hash`, hash Argon2 ou senha clara."""
    student_secret = "SegredoSuperUnicoAluno!2026"
    prof_secret = "SegredoSuperUnicoProf!2026"

    _, prof_token = _seed_professor_and_login(
        test_client,
        "prof.auditoria@utfpr.edu.br",
        password=prof_secret,
    )

    responses = [
        test_client.get("/api/v1/health"),
        test_client.post(
            "/api/v1/auth/register",
            json={
                "email": "auditoria@alunos.utfpr.edu.br",
                "password": student_secret,
            },
        ),
        test_client.post(
            "/api/v1/auth/register",
            json={
                "email": "auditoria@alunos.utfpr.edu.br",
                "password": student_secret,
            },
        ),
        test_client.post(
            "/api/v1/auth/login",
            json={
                "email": "auditoria@alunos.utfpr.edu.br",
                "password": student_secret,
            },
        ),
        test_client.post(
            "/api/v1/auth/login",
            json={
                "email": "auditoria@alunos.utfpr.edu.br",
                "password": "SenhaIncorreta!999",
            },
        ),
        test_client.post(
            "/api/v1/auth/login",
            json={
                "email": "prof.auditoria@utfpr.edu.br",
                "password": prof_secret,
            },
        ),
    ]

    student_token = responses[3].json()["access_token"]

    session_created = test_client.post(
        "/api/v1/sessions",
        json={"title": "Sessão Auditoria de Respostas"},
        headers=_auth_header(prof_token),
    )
    session_id = session_created.json()["id"]
    join_code = session_created.json()["join_code"]

    responses.extend(
        [
            session_created,
            test_client.get("/api/v1/auth/me", headers=_auth_header(student_token)),
            test_client.get("/api/v1/auth/me", headers=_auth_header(prof_token)),
            test_client.get("/api/v1/sessions", headers=_auth_header(prof_token)),
            test_client.get(
                f"/api/v1/sessions/join/{join_code}",
                headers=_auth_header(student_token),
            ),
            test_client.patch(
                f"/api/v1/sessions/{session_id}/close",
                headers=_auth_header(student_token),
            ),
            test_client.patch(
                f"/api/v1/sessions/{session_id}/close",
                headers=_auth_header(prof_token),
            ),
            test_client.get(
                f"/api/v1/sessions/join/{join_code}",
                headers=_auth_header(student_token),
            ),
        ]
    )

    for resp in responses:
        raw_body = resp.text
        parsed_keys = _collect_all_keys(resp.json())

        assert "password_hash" not in parsed_keys
        assert "password" not in parsed_keys
        assert "password_hash" not in raw_body
        assert "$argon2" not in raw_body
        assert student_secret not in raw_body
        assert prof_secret not in raw_body
