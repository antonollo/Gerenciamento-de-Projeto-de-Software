"""Testes de integração de dúvidas anônimas, listagem priorizada, votação única e estados."""

from fastapi.testclient import TestClient

from app.connections.database.session import get_session_factory
from app.core.config.settings import get_settings
from app.models.question import Question, QuestionStatus, Vote
from app.models.user import User
from app.security.permissions.rbac import get_auth_provider
from app.services.auth_service import seed_professor
from sqlalchemy import select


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


def _create_session(client: TestClient, prof_token: str, title: str = "Aula Teste") -> int:
    resp = client.post(
        "/api/v1/sessions",
        json={"title": title},
        headers=_auth_header(prof_token),
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def test_student_creates_anonymous_question_and_persists_across_reads(
    test_client: TestClient,
) -> None:
    """Estudante cria dúvida em sessão ativa com status `aberta`, sem vazar `author_id`."""
    prof_token = _create_professor_and_login(test_client, "prof@utfpr.edu.br")
    student_token = _register_student_and_login(
        test_client, "aluno@alunos.utfpr.edu.br"
    )
    session_id = _create_session(test_client, prof_token, "Engenharia de Software")

    created = test_client.post(
        f"/api/v1/sessions/{session_id}/questions",
        json={"content": "  Qual a diferença entre polling e WebSocket?  "},
        headers=_auth_header(student_token),
    )
    assert created.status_code == 201
    data = created.json()
    assert set(data.keys()) == {
        "id",
        "session_id",
        "content",
        "status",
        "votes_count",
        "has_voted",
        "created_at",
    }
    assert data["session_id"] == session_id
    assert data["content"] == "Qual a diferença entre polling e WebSocket?"
    assert data["status"] == "aberta"
    assert data["votes_count"] == 0
    assert data["has_voted"] is False
    assert "author_id" not in data

    # Persistência confirmada tanto para o estudante quanto para o professor
    for token in (student_token, prof_token):
        listed = test_client.get(
            f"/api/v1/sessions/{session_id}/questions",
            headers=_auth_header(token),
        )
        assert listed.status_code == 200
        items = listed.json()
        assert len(items) == 1
        assert items[0]["id"] == data["id"]
        assert items[0]["content"] == data["content"]
        assert "author_id" not in items[0]


def test_create_question_rejects_empty_text_professor_unauth_missing_and_closed_session(
    test_client: TestClient,
) -> None:
    """Valida rejeições de criação: sem token (401), professor (403), texto vazio (422), inexistente (404) e encerrada (409)."""
    prof_token = _create_professor_and_login(test_client, "prof@utfpr.edu.br")
    student_token = _register_student_and_login(
        test_client, "aluno@alunos.utfpr.edu.br"
    )
    session_id = _create_session(test_client, prof_token)

    # Sem autenticação -> 401
    unauth = test_client.post(
        f"/api/v1/sessions/{session_id}/questions",
        json={"content": "Dúvida sem token válido"},
    )
    assert unauth.status_code == 401

    # Professor tentando enviar dúvida discente -> 403
    as_prof = test_client.post(
        f"/api/v1/sessions/{session_id}/questions",
        json={"content": "Professor tentando enviar como aluno"},
        headers=_auth_header(prof_token),
    )
    assert as_prof.status_code == 403

    # Texto vazio / só espaços / muito curto -> 422
    for invalid_content in ("", "     ", "oi"):
        bad = test_client.post(
            f"/api/v1/sessions/{session_id}/questions",
            json={"content": invalid_content},
            headers=_auth_header(student_token),
        )
        assert bad.status_code == 422

    # Sessão inexistente -> 404
    missing = test_client.post(
        "/api/v1/sessions/999999/questions",
        json={"content": "Dúvida em sessão que não existe"},
        headers=_auth_header(student_token),
    )
    assert missing.status_code == 404

    # Encerrar a sessão -> criação bloqueada com 409 Conflict e sem persistir
    closed = test_client.patch(
        f"/api/v1/sessions/{session_id}/close",
        headers=_auth_header(prof_token),
    )
    assert closed.status_code == 200

    after_close = test_client.post(
        f"/api/v1/sessions/{session_id}/questions",
        json={"content": "Dúvida após o encerramento da aula"},
        headers=_auth_header(student_token),
    )
    assert after_close.status_code == 409

    listed = test_client.get(
        f"/api/v1/sessions/{session_id}/questions",
        headers=_auth_header(student_token),
    )
    assert listed.status_code == 200
    assert listed.json() == []


def test_list_questions_orders_by_votes_or_recency_and_filters_by_status(
    test_client: TestClient,
) -> None:
    """Valida ordenação `sort=votes` (com desempate por recência), `sort=recent` e filtro `status`."""
    prof_token = _create_professor_and_login(test_client, "prof@utfpr.edu.br")
    s1_token = _register_student_and_login(test_client, "a1@alunos.utfpr.edu.br")
    s2_token = _register_student_and_login(test_client, "a2@alunos.utfpr.edu.br")
    session_id = _create_session(test_client, prof_token)

    q1 = test_client.post(
        f"/api/v1/sessions/{session_id}/questions",
        json={"content": "Primeira dúvida enviada na aula"},
        headers=_auth_header(s1_token),
    ).json()
    q2 = test_client.post(
        f"/api/v1/sessions/{session_id}/questions",
        json={"content": "Segunda dúvida enviada na aula"},
        headers=_auth_header(s1_token),
    ).json()
    q3 = test_client.post(
        f"/api/v1/sessions/{session_id}/questions",
        json={"content": "Terceira dúvida enviada na aula"},
        headers=_auth_header(s2_token),
    ).json()

    # Insere votos e um status diferente diretamente no banco para testar ordenação/filtro do GET
    with get_session_factory()() as db:
        u1 = db.scalar(select(User).where(User.email == "a1@alunos.utfpr.edu.br"))
        u2 = db.scalar(select(User).where(User.email == "a2@alunos.utfpr.edu.br"))
        assert u1 is not None and u2 is not None

        # q2 recebe 2 votos, q1 recebe 1 voto, q3 recebe 0 votos
        db.add_all(
            [
                Vote(question_id=q2["id"], user_id=u1.id),
                Vote(question_id=q2["id"], user_id=u2.id),
                Vote(question_id=q1["id"], user_id=u2.id),
            ]
        )
        q3_orm = db.get(Question, q3["id"])
        assert q3_orm is not None
        q3_orm.status = QuestionStatus.RESOLVIDA
        db.commit()

    # sort=votes (padrão) para s1 -> q2 (2 votos, has_voted=True), q1 (1 voto, has_voted=False), q3 (0)
    by_votes = test_client.get(
        f"/api/v1/sessions/{session_id}/questions?sort=votes",
        headers=_auth_header(s1_token),
    )
    assert by_votes.status_code == 200
    items = by_votes.json()
    assert [item["id"] for item in items] == [q2["id"], q1["id"], q3["id"]]
    assert items[0]["votes_count"] == 2 and items[0]["has_voted"] is True
    assert items[1]["votes_count"] == 1 and items[1]["has_voted"] is False
    assert items[2]["votes_count"] == 0 and items[2]["has_voted"] is False

    # sort=recent -> mais recente primeiro: q3, q2, q1
    by_recent = test_client.get(
        f"/api/v1/sessions/{session_id}/questions?sort=recent",
        headers=_auth_header(s2_token),
    )
    assert by_recent.status_code == 200
    assert [item["id"] for item in by_recent.json()] == [q3["id"], q2["id"], q1["id"]]

    # Filtro por status=resolvida
    only_resolved = test_client.get(
        f"/api/v1/sessions/{session_id}/questions?status=resolvida",
        headers=_auth_header(prof_token),
    )
    assert only_resolved.status_code == 200
    assert [item["id"] for item in only_resolved.json()] == [q3["id"]]

    # Filtro status inválido -> 422
    invalid_filter = test_client.get(
        f"/api/v1/sessions/{session_id}/questions?status=inexistente",
        headers=_auth_header(prof_token),
    )
    assert invalid_filter.status_code == 422

    # Listagem em sessão inexistente -> 404
    missing_session = test_client.get(
        "/api/v1/sessions/999999/questions",
        headers=_auth_header(prof_token),
    )
    assert missing_session.status_code == 404


def test_student_vote_toggle_isolates_has_voted_between_students_and_blocks_closed_session(
    test_client: TestClient,
) -> None:
    """Valida primeiro voto, remoção (toggle), isolamento de `has_voted` entre 2 alunos e bloqueio em sessão encerrada."""
    prof_token = _create_professor_and_login(test_client, "prof@utfpr.edu.br")
    s1_token = _register_student_and_login(test_client, "aluno1@alunos.utfpr.edu.br")
    s2_token = _register_student_and_login(test_client, "aluno2@alunos.utfpr.edu.br")
    session_id = _create_session(test_client, prof_token, "Aula Votação")
    other_session_id = _create_session(test_client, prof_token, "Outra Aula")

    q = test_client.post(
        f"/api/v1/sessions/{session_id}/questions",
        json={"content": "Dúvida que vai receber apoios da turma"},
        headers=_auth_header(s1_token),
    ).json()
    q_id = q["id"]

    # Professor tentando votar -> 403
    prof_vote = test_client.post(
        f"/api/v1/sessions/{session_id}/questions/{q_id}/vote",
        headers=_auth_header(prof_token),
    )
    assert prof_vote.status_code == 403

    # Isolamento entre sessões: votar na dúvida usando ID de outra sessão -> 404
    wrong_session_vote = test_client.post(
        f"/api/v1/sessions/{other_session_id}/questions/{q_id}/vote",
        headers=_auth_header(s1_token),
    )
    assert wrong_session_vote.status_code == 404

    # Estudante 1 apoia pela primeira vez -> votes_count=1, has_voted=True
    v1 = test_client.post(
        f"/api/v1/sessions/{session_id}/questions/{q_id}/vote",
        headers=_auth_header(s1_token),
    )
    assert v1.status_code == 200
    assert v1.json() == {"question_id": q_id, "votes_count": 1, "has_voted": True}

    # Estudante 2 consulta lista antes de votar -> votes_count=1, has_voted=False (isolado)
    s2_list_before = test_client.get(
        f"/api/v1/sessions/{session_id}/questions",
        headers=_auth_header(s2_token),
    ).json()
    assert s2_list_before[0]["votes_count"] == 1
    assert s2_list_before[0]["has_voted"] is False

    # Estudante 2 apoia -> votes_count=2, has_voted=True
    v2 = test_client.post(
        f"/api/v1/sessions/{session_id}/questions/{q_id}/vote",
        headers=_auth_header(s2_token),
    )
    assert v2.status_code == 200
    assert v2.json() == {"question_id": q_id, "votes_count": 2, "has_voted": True}

    # Estudante 1 remove o próprio voto -> votes_count=1, has_voted=False para s1 e True para s2
    v1_remove = test_client.post(
        f"/api/v1/sessions/{session_id}/questions/{q_id}/vote",
        headers=_auth_header(s1_token),
    )
    assert v1_remove.status_code == 200
    assert v1_remove.json() == {
        "question_id": q_id,
        "votes_count": 1,
        "has_voted": False,
    }

    s1_list = test_client.get(
        f"/api/v1/sessions/{session_id}/questions",
        headers=_auth_header(s1_token),
    ).json()
    s2_list = test_client.get(
        f"/api/v1/sessions/{session_id}/questions",
        headers=_auth_header(s2_token),
    ).json()
    assert s1_list[0]["votes_count"] == 1 and s1_list[0]["has_voted"] is False
    assert s2_list[0]["votes_count"] == 1 and s2_list[0]["has_voted"] is True

    # Encerrar a sessão bloqueia novos votos e remoções com 409, preservando contagem
    close_resp = test_client.patch(
        f"/api/v1/sessions/{session_id}/close",
        headers=_auth_header(prof_token),
    )
    assert close_resp.status_code == 200

    vote_after_close = test_client.post(
        f"/api/v1/sessions/{session_id}/questions/{q_id}/vote",
        headers=_auth_header(s2_token),
    )
    assert vote_after_close.status_code == 409

    list_after_close = test_client.get(
        f"/api/v1/sessions/{session_id}/questions",
        headers=_auth_header(s2_token),
    ).json()
    assert list_after_close[0]["votes_count"] == 1
    assert list_after_close[0]["has_voted"] is True


def test_creator_professor_updates_question_status_and_blocks_unauthorized_or_invalid(
    test_client: TestClient,
) -> None:
    """Professor criador transita entre aberta/visualizada/resolvida; aluno/outro prof -> 403; status inválido -> 422."""
    prof1_token = _create_professor_and_login(test_client, "prof1@utfpr.edu.br")
    prof2_token = _create_professor_and_login(test_client, "prof2@utfpr.edu.br")
    student_token = _register_student_and_login(
        test_client, "aluno@alunos.utfpr.edu.br"
    )
    session_id = _create_session(test_client, prof1_token, "Aula Estados")
    other_session_id = _create_session(test_client, prof1_token, "Outra Sessão")

    q = test_client.post(
        f"/api/v1/sessions/{session_id}/questions",
        json={"content": "Podemos revisar a diferença de 403 e 401?"},
        headers=_auth_header(student_token),
    ).json()
    q_id = q["id"]

    # Estudante apoia a dúvida para garantir que votes_count seja preservado na resposta do PATCH
    vote_resp = test_client.post(
        f"/api/v1/sessions/{session_id}/questions/{q_id}/vote",
        headers=_auth_header(student_token),
    )
    assert vote_resp.status_code == 200

    # Sem token -> 401
    unauth = test_client.patch(
        f"/api/v1/sessions/{session_id}/questions/{q_id}/status",
        json={"status": "visualizada"},
    )
    assert unauth.status_code == 401

    # Estudante tentando alterar estado -> 403
    as_student = test_client.patch(
        f"/api/v1/sessions/{session_id}/questions/{q_id}/status",
        json={"status": "visualizada"},
        headers=_auth_header(student_token),
    )
    assert as_student.status_code == 403

    # Outro professor (não criador da sessão) -> 403
    as_other_prof = test_client.patch(
        f"/api/v1/sessions/{session_id}/questions/{q_id}/status",
        json={"status": "visualizada"},
        headers=_auth_header(prof2_token),
    )
    assert as_other_prof.status_code == 403

    # Estado inválido -> 422
    invalid_status = test_client.patch(
        f"/api/v1/sessions/{session_id}/questions/{q_id}/status",
        json={"status": "em_andamento"},
        headers=_auth_header(prof1_token),
    )
    assert invalid_status.status_code == 422

    # Isolamento entre sessões -> 404
    wrong_session = test_client.patch(
        f"/api/v1/sessions/{other_session_id}/questions/{q_id}/status",
        json={"status": "visualizada"},
        headers=_auth_header(prof1_token),
    )
    assert wrong_session.status_code == 404

    # Transições válidas pelo professor criador: aberta -> visualizada -> resolvida -> aberta
    for target_status in ("visualizada", "resolvida", "aberta"):
        updated = test_client.patch(
            f"/api/v1/sessions/{session_id}/questions/{q_id}/status",
            json={"status": target_status},
            headers=_auth_header(prof1_token),
        )
        assert updated.status_code == 200
        body = updated.json()
        assert body["id"] == q_id
        assert body["status"] == target_status
        assert body["votes_count"] == 1
        assert body["has_voted"] is False
        assert "author_id" not in body

    # Confirma persistência da última transição na leitura do estudante
    student_view = test_client.get(
        f"/api/v1/sessions/{session_id}/questions",
        headers=_auth_header(student_token),
    ).json()
    assert student_view[0]["status"] == "aberta"
    assert student_view[0]["has_voted"] is True
