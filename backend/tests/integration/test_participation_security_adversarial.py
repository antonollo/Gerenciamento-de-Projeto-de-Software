"""Suíte adversarial de privacidade (R2), concorrência de votos, isolamento e RBAC no módulo de participação."""

from concurrent.futures import ThreadPoolExecutor
import logging
from threading import Barrier
from typing import Any

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import func, select

from app.connections.database.session import get_session_factory
from app.core.config.settings import get_settings
from app.models.question import Question, QuestionStatus, Vote
from app.models.user import UserRole
from app.security.permissions.rbac import get_auth_provider
from app.services.auth_service import seed_professor

FORBIDDEN_PRIVACY_KEYS: set[str] = {
    "author_id",
    "author",
    "author_email",
    "author_name",
    "user_id",
    "user",
    "email",
    "name",
    "student_name",
    "matricula",
    "ra",
    "voters",
    "voter_ids",
    "votes",
    "password",
    "password_hash",
}

ALLOWED_QUESTION_KEYS: set[str] = {
    "id",
    "session_id",
    "content",
    "status",
    "votes_count",
    "has_voted",
    "created_at",
}

ALLOWED_VOTE_KEYS: set[str] = {
    "question_id",
    "votes_count",
    "has_voted",
}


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


def _create_session(client: TestClient, prof_token: str, title: str) -> int:
    resp = client.post(
        "/api/v1/sessions",
        json={"title": title},
        headers=_auth_header(prof_token),
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def _collect_all_keys(obj: Any) -> set[str]:
    """Coleta recursivamente todas as chaves de dicionários em qualquer profundidade de um JSON."""
    keys: set[str] = set()
    if isinstance(obj, dict):
        for key, value in obj.items():
            keys.add(str(key))
            keys.update(_collect_all_keys(value))
    elif isinstance(obj, list):
        for item in obj:
            keys.update(_collect_all_keys(item))
    return keys


def _assert_no_identity_leak(
    payload: Any,
    raw_body: str,
    *,
    sensitive_values: list[str],
    expected_item_keys: set[str] | None = None,
) -> None:
    """Garante ausência recursiva de chaves/valores pessoais e conformidade estrita com a allowlist."""
    all_keys = _collect_all_keys(payload)
    leaked_keys = all_keys & FORBIDDEN_PRIVACY_KEYS
    assert not leaked_keys, f"Chaves sensíveis vazadas na resposta: {leaked_keys}"

    lowered_body = raw_body.lower()
    for secret in sensitive_values:
        assert secret.lower() not in lowered_body, (
            f"Dado pessoal '{secret}' encontrado no corpo bruto da resposta."
        )

    if expected_item_keys is not None:
        items = payload if isinstance(payload, list) else [payload]
        for item in items:
            assert isinstance(item, dict)
            assert set(item.keys()) == expected_item_keys


def test_recursive_anonymity_audit_across_all_participation_endpoints_and_roles(
    test_client: TestClient,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Risco R2: nenhuma resposta (ou log) de criação, listagem, voto ou status expõe identidade."""
    prof_creator_email = "prof.criador.r2@utfpr.edu.br"
    prof_other_email = "prof.visitante.r2@utfpr.edu.br"
    author_email = "autor.sigiloso@alunos.utfpr.edu.br"
    voter_email = "votante.sigiloso@alunos.utfpr.edu.br"

    sensitive_values = [
        prof_creator_email,
        prof_other_email,
        author_email,
        voter_email,
        "autor.sigiloso",
        "votante.sigiloso",
        "prof.criador.r2",
    ]

    _, prof_creator_token = _seed_professor_and_login(test_client, prof_creator_email)
    _, prof_other_token = _seed_professor_and_login(test_client, prof_other_email)
    author_id, author_token = _register_student_and_login(test_client, author_email)
    voter_id, voter_token = _register_student_and_login(test_client, voter_email)

    session_id = _create_session(
        test_client, prof_creator_token, "Auditoria de Anonimato R2"
    )

    with caplog.at_level(logging.DEBUG, logger="app"):
        # 1. Criação de dúvida anônima (estudante autor)
        create_resp = test_client.post(
            f"/api/v1/sessions/{session_id}/questions",
            json={"content": "Como provar que o anonimato não vaza na API?"},
            headers=_auth_header(author_token),
        )
        assert create_resp.status_code == 201
        _assert_no_identity_leak(
            create_resp.json(),
            create_resp.text,
            sensitive_values=sensitive_values,
            expected_item_keys=ALLOWED_QUESTION_KEYS,
        )
        question_id = create_resp.json()["id"]

        # 2. Voto pelo segundo estudante e pelo próprio autor, depois remoção do voto
        for token in (voter_token, author_token, voter_token):
            vote_resp = test_client.post(
                f"/api/v1/sessions/{session_id}/questions/{question_id}/vote",
                headers=_auth_header(token),
            )
            assert vote_resp.status_code == 200
            _assert_no_identity_leak(
                vote_resp.json(),
                vote_resp.text,
                sensitive_values=sensitive_values,
                expected_item_keys=ALLOWED_VOTE_KEYS,
            )

        # 3. Alteração de estado pelo professor criador
        for target_status in ("visualizada", "resolvida", "aberta"):
            status_resp = test_client.patch(
                f"/api/v1/sessions/{session_id}/questions/{question_id}/status",
                json={"status": target_status},
                headers=_auth_header(prof_creator_token),
            )
            assert status_resp.status_code == 200
            _assert_no_identity_leak(
                status_resp.json(),
                status_resp.text,
                sensitive_values=sensitive_values,
                expected_item_keys=ALLOWED_QUESTION_KEYS,
            )

        # 4. Listagem sob TODOS os papéis e variações de ordenação/filtro
        all_tokens = (
            author_token,
            voter_token,
            prof_creator_token,
            prof_other_token,
        )
        query_variants = (
            "",
            "?sort=votes",
            "?sort=recent",
            "?status=all",
            "?status=aberta",
            "?sort=votes&status=aberta",
        )
        for token in all_tokens:
            for qs in query_variants:
                list_resp = test_client.get(
                    f"/api/v1/sessions/{session_id}/questions{qs}",
                    headers=_auth_header(token),
                )
                assert list_resp.status_code == 200
                _assert_no_identity_leak(
                    list_resp.json(),
                    list_resp.text,
                    sensitive_values=sensitive_values,
                    expected_item_keys=ALLOWED_QUESTION_KEYS,
                )

        # 5. Respostas de erro também não podem vazar identidade de autor ou votantes
        error_responses = [
            test_client.patch(
                f"/api/v1/sessions/{session_id}/questions/{question_id}/status",
                json={"status": "resolvida"},
                headers=_auth_header(author_token),
            ),
            test_client.patch(
                f"/api/v1/sessions/{session_id}/questions/{question_id}/status",
                json={"status": "resolvida"},
                headers=_auth_header(prof_other_token),
            ),
            test_client.post(
                f"/api/v1/sessions/{session_id}/questions/{question_id}/vote",
                headers=_auth_header(prof_creator_token),
            ),
        ]
        for err_resp in error_responses:
            assert err_resp.status_code == 403
            _assert_no_identity_leak(
                err_resp.json(),
                err_resp.text,
                sensitive_values=sensitive_values,
            )

    # 6. Logs da aplicação não devem correlacionar author_id/e-mails com o texto da dúvida
    combined_logs = "\n".join(record.getMessage() for record in caplog.records)
    assert author_email not in combined_logs
    assert voter_email not in combined_logs
    assert f"author_id={author_id}" not in combined_logs
    assert f"user_id={voter_id}" not in combined_logs


def test_concurrent_votes_by_same_student_never_duplicate_or_return_500(
    test_client: TestClient,
) -> None:
    """Cliques concorrentes do mesmo estudante (adicionar e remover voto) mantêm integridade sem erro 500."""
    _, prof_token = _seed_professor_and_login(
        test_client, "prof.concorrencia@utfpr.edu.br"
    )
    student_id, student_token = _register_student_and_login(
        test_client, "aluno.duploclique@alunos.utfpr.edu.br"
    )
    session_id = _create_session(test_client, prof_token, "Teste de Concorrência")

    q_resp = test_client.post(
        f"/api/v1/sessions/{session_id}/questions",
        json={"content": "Dúvida sujeita a duplo clique simultâneo"},
        headers=_auth_header(student_token),
    )
    assert q_resp.status_code == 201
    question_id = q_resp.json()["id"]

    # Rajada 1: 6 requisições simultâneas do mesmo estudante tentando votar inicialmente
    workers = 6
    barrier = Barrier(workers)

    def _fire_vote() -> tuple[int, dict[str, Any]]:
        barrier.wait(timeout=5)
        resp = test_client.post(
            f"/api/v1/sessions/{session_id}/questions/{question_id}/vote",
            headers=_auth_header(student_token),
        )
        return resp.status_code, resp.json()

    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda _: _fire_vote(), range(workers)))

    assert all(code == 200 for code, _ in results), f"Status inesperados: {results}"
    for _, body in results:
        assert set(body.keys()) == ALLOWED_VOTE_KEYS
        assert body["question_id"] == question_id
        assert body["votes_count"] in (0, 1)

    with get_session_factory()() as db:
        rows_for_student = db.scalar(
            select(func.count(Vote.id)).where(
                Vote.question_id == question_id,
                Vote.user_id == student_id,
            )
        )
        total_rows = db.scalar(
            select(func.count(Vote.id)).where(Vote.question_id == question_id)
        )

    assert rows_for_student in (0, 1)
    assert total_rows == rows_for_student

    # Garante que há exatamente 1 voto antes de testar rajada concorrente de remoção/toggle
    if rows_for_student == 0:
        seed_vote = test_client.post(
            f"/api/v1/sessions/{session_id}/questions/{question_id}/vote",
            headers=_auth_header(student_token),
        )
        assert seed_vote.status_code == 200
        assert seed_vote.json()["has_voted"] is True

    # Rajada 2: 6 requisições simultâneas a partir de estado já votado (remoção concorrente)
    barrier_unvote = Barrier(workers)

    def _fire_unvote() -> tuple[int, dict[str, Any]]:
        barrier_unvote.wait(timeout=5)
        resp = test_client.post(
            f"/api/v1/sessions/{session_id}/questions/{question_id}/vote",
            headers=_auth_header(student_token),
        )
        return resp.status_code, resp.json()

    with ThreadPoolExecutor(max_workers=workers) as pool:
        unvote_results = list(pool.map(lambda _: _fire_unvote(), range(workers)))

    assert all(code == 200 for code, _ in unvote_results), (
        f"Erro sob remoção concorrente: {unvote_results}"
    )

    with get_session_factory()() as db:
        rows_after = db.scalar(
            select(func.count(Vote.id)).where(
                Vote.question_id == question_id,
                Vote.user_id == student_id,
            )
        )
    assert rows_after in (0, 1)


def test_concurrent_votes_from_multiple_distinct_students_persist_all_votes(
    test_client: TestClient,
) -> None:
    """Múltiplos estudantes votando simultaneamente na mesma dúvida têm todos os votos contabilizados."""
    _, prof_token = _seed_professor_and_login(
        test_client, "prof.turma@utfpr.edu.br"
    )
    student_tokens = [
        _register_student_and_login(
            test_client, f"aluno.concurrent.{idx}@alunos.utfpr.edu.br"
        )[1]
        for idx in range(5)
    ]
    session_id = _create_session(test_client, prof_token, "Votação Coletiva")

    q_resp = test_client.post(
        f"/api/v1/sessions/{session_id}/questions",
        json={"content": "Dúvida apoiada por toda a turma ao mesmo tempo"},
        headers=_auth_header(student_tokens[0]),
    )
    assert q_resp.status_code == 201
    question_id = q_resp.json()["id"]

    barrier = Barrier(len(student_tokens))

    def _vote_with_token(token: str) -> tuple[int, dict[str, Any]]:
        barrier.wait(timeout=5)
        resp = test_client.post(
            f"/api/v1/sessions/{session_id}/questions/{question_id}/vote",
            headers=_auth_header(token),
        )
        return resp.status_code, resp.json()

    with ThreadPoolExecutor(max_workers=len(student_tokens)) as pool:
        results = list(pool.map(_vote_with_token, student_tokens))

    assert all(code == 200 for code, _ in results)
    assert all(body["has_voted"] is True for _, body in results)

    listing = test_client.get(
        f"/api/v1/sessions/{session_id}/questions",
        headers=_auth_header(prof_token),
    )
    assert listing.status_code == 200
    assert listing.json()[0]["votes_count"] == len(student_tokens)


def test_cross_session_isolation_blocks_leaks_votes_and_status_mutations(
    test_client: TestClient,
) -> None:
    """Dúvidas, votos e alterações de estado são estritamente isolados por `session_id`."""
    _, prof_a_token = _seed_professor_and_login(test_client, "profa.iso@utfpr.edu.br")
    _, prof_b_token = _seed_professor_and_login(test_client, "profb.iso@utfpr.edu.br")
    _, student_token = _register_student_and_login(
        test_client, "aluno.iso@alunos.utfpr.edu.br"
    )

    session_a1 = _create_session(test_client, prof_a_token, "Turma A - Aula 1")
    session_a2 = _create_session(test_client, prof_a_token, "Turma A - Aula 2")
    session_b = _create_session(test_client, prof_b_token, "Turma B - Aula 1")

    q_a1 = test_client.post(
        f"/api/v1/sessions/{session_a1}/questions",
        json={"content": "Dúvida exclusiva da Turma A - Aula 1"},
        headers=_auth_header(student_token),
    ).json()
    q_b = test_client.post(
        f"/api/v1/sessions/{session_b}/questions",
        json={"content": "Dúvida exclusiva da Turma B"},
        headers=_auth_header(student_token),
    ).json()

    # Listagens não misturam dúvidas entre sessões
    list_a1 = test_client.get(
        f"/api/v1/sessions/{session_a1}/questions",
        headers=_auth_header(student_token),
    ).json()
    list_a2 = test_client.get(
        f"/api/v1/sessions/{session_a2}/questions",
        headers=_auth_header(prof_a_token),
    ).json()
    list_b = test_client.get(
        f"/api/v1/sessions/{session_b}/questions",
        headers=_auth_header(prof_b_token),
    ).json()

    assert [item["id"] for item in list_a1] == [q_a1["id"]]
    assert list_a2 == []
    assert [item["id"] for item in list_b] == [q_b["id"]]

    # Votar em dúvida de A1 usando session_id de A2 ou B -> 404
    for wrong_session in (session_a2, session_b):
        cross_vote = test_client.post(
            f"/api/v1/sessions/{wrong_session}/questions/{q_a1['id']}/vote",
            headers=_auth_header(student_token),
        )
        assert cross_vote.status_code == 404

    # Alterar status de dúvida de A1 passando session_id de A2 (mesmo professor!) -> 404
    cross_status_same_prof = test_client.patch(
        f"/api/v1/sessions/{session_a2}/questions/{q_a1['id']}/status",
        json={"status": "resolvida"},
        headers=_auth_header(prof_a_token),
    )
    assert cross_status_same_prof.status_code == 404

    # Professor B tentando alterar status da dúvida de A1 passando session_id de B -> 404
    cross_status_other_prof_wrong_session = test_client.patch(
        f"/api/v1/sessions/{session_b}/questions/{q_a1['id']}/status",
        json={"status": "resolvida"},
        headers=_auth_header(prof_b_token),
    )
    assert cross_status_other_prof_wrong_session.status_code == 404

    # Professor B tentando alterar status da dúvida de A1 passando session_id real de A1 -> 403
    cross_status_other_prof_real_session = test_client.patch(
        f"/api/v1/sessions/{session_a1}/questions/{q_a1['id']}/status",
        json={"status": "resolvida"},
        headers=_auth_header(prof_b_token),
    )
    assert cross_status_other_prof_real_session.status_code == 403

    # Dúvida em A1 segue intacta: status aberta e 0 votos
    after_a1 = test_client.get(
        f"/api/v1/sessions/{session_a1}/questions",
        headers=_auth_header(prof_a_token),
    ).json()
    assert len(after_a1) == 1
    assert after_a1[0]["status"] == QuestionStatus.ABERTA.value
    assert after_a1[0]["votes_count"] == 0


@pytest.mark.parametrize(
    "malicious_create_payload",
    [
        {"content": "Tentativa com author_id injetado", "author_id": 999},
        {"content": "Tentativa com status já resolvido", "status": "resolvida"},
        {"content": "Tentativa com contagem falsa", "votes_count": 50},
        {"content": "Tentativa com session_id extra", "session_id": 1},
    ],
)
def test_participation_endpoints_block_mass_assignment_without_persisting(
    test_client: TestClient,
    malicious_create_payload: dict[str, Any],
) -> None:
    """Payloads com campos extras proibidos retornam 422 e não alteram o banco."""
    _, prof_token = _seed_professor_and_login(test_client, "prof.mass@utfpr.edu.br")
    _, student_token = _register_student_and_login(
        test_client, "aluno.mass@alunos.utfpr.edu.br"
    )
    session_id = _create_session(test_client, prof_token, "Teste Mass Assignment")

    resp = test_client.post(
        f"/api/v1/sessions/{session_id}/questions",
        json=malicious_create_payload,
        headers=_auth_header(student_token),
    )
    assert resp.status_code == 422

    with get_session_factory()() as db:
        count = db.scalar(
            select(func.count(Question.id)).where(Question.session_id == session_id)
        )
        assert count == 0


def test_status_update_blocks_mass_assignment_and_forged_role_claims(
    test_client: TestClient,
) -> None:
    """Defesa em profundidade: mass assignment no PATCH retorna 422 e claim `role` forjada retorna 403."""
    prof_id, prof_token = _seed_professor_and_login(
        test_client, "prof.forged@utfpr.edu.br"
    )
    student_id, student_token = _register_student_and_login(
        test_client, "aluno.forged@alunos.utfpr.edu.br"
    )
    session_id = _create_session(test_client, prof_token, "Defesa em Profundidade")

    q_id = test_client.post(
        f"/api/v1/sessions/{session_id}/questions",
        json={"content": "Dúvida para teste de claim forjada"},
        headers=_auth_header(student_token),
    ).json()["id"]

    # Mass assignment no PATCH /status -> 422
    for bad_patch in (
        {"status": "visualizada", "author_id": 1},
        {"status": "visualizada", "content": "Texto adulterado"},
        {"status": "visualizada", "votes_count": 999},
    ):
        resp = test_client.patch(
            f"/api/v1/sessions/{session_id}/questions/{q_id}/status",
            json=bad_patch,
            headers=_auth_header(prof_token),
        )
        assert resp.status_code == 422

    # Token de estudante com claim forjada role="professor" -> bloqueado com 403 (banco prevalece)
    auth_provider = get_auth_provider(get_settings())
    student_as_prof_token = auth_provider.create_access_token(
        user_id=student_id,
        email="aluno.forged@alunos.utfpr.edu.br",
        role=UserRole.PROFESSOR,
    )
    forged_status = test_client.patch(
        f"/api/v1/sessions/{session_id}/questions/{q_id}/status",
        json={"status": "resolvida"},
        headers=_auth_header(student_as_prof_token),
    )
    assert forged_status.status_code == 403

    # Token de professor com claim forjada role="student" -> bloqueado com 403 ao criar dúvida ou votar
    prof_as_student_token = auth_provider.create_access_token(
        user_id=prof_id,
        email="prof.forged@utfpr.edu.br",
        role=UserRole.STUDENT,
    )
    forged_create = test_client.post(
        f"/api/v1/sessions/{session_id}/questions",
        json={"content": "Professor forjando papel de estudante"},
        headers=_auth_header(prof_as_student_token),
    )
    assert forged_create.status_code == 403

    forged_vote = test_client.post(
        f"/api/v1/sessions/{session_id}/questions/{q_id}/vote",
        headers=_auth_header(prof_as_student_token),
    )
    assert forged_vote.status_code == 403
