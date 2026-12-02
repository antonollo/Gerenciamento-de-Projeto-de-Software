"""Testes unitários dos schemas Pydantic de dúvidas e votos (fronteira de anonimato R2)."""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from app.models.question import Question, QuestionStatus
from app.schemas.requests.question import (
    CreateQuestionRequest,
    UpdateQuestionStatusRequest,
)
from app.schemas.responses.question import QuestionPublicResponse, VoteToggleResponse


def test_create_question_request_strips_and_validates_bounds_and_extra_fields() -> None:
    """`CreateQuestionRequest` faz strip, valida [5, 500] chars e bloqueia campos extras."""
    valid = CreateQuestionRequest(content="   Como funciona o polling leve?   ")
    assert valid.content == "Como funciona o polling leve?"

    # Texto vazio ou apenas espaços -> ValidationError
    with pytest.raises(ValidationError):
        CreateQuestionRequest(content="     ")

    # Abaixo do mínimo de 5 caracteres após strip -> ValidationError
    with pytest.raises(ValidationError):
        CreateQuestionRequest(content="  oi  ")

    # Acima de 500 caracteres -> ValidationError
    with pytest.raises(ValidationError):
        CreateQuestionRequest(content="a" * 501)

    # Tentativa de injetar author_id ou status -> bloqueada por extra="forbid"
    with pytest.raises(ValidationError):
        CreateQuestionRequest(content="Pergunta válida", author_id=1)  # type: ignore[call-arg]

    with pytest.raises(ValidationError):
        CreateQuestionRequest(content="Pergunta válida", status="resolvida")  # type: ignore[call-arg]


def test_update_question_status_request_accepts_only_valid_enum_values() -> None:
    """`UpdateQuestionStatusRequest` aceita apenas aberta|visualizada|resolvida."""
    for raw_status in ("aberta", "visualizada", "resolvida"):
        req = UpdateQuestionStatusRequest(status=raw_status)  # type: ignore[arg-type]
        assert req.status.value == raw_status

    with pytest.raises(ValidationError):
        UpdateQuestionStatusRequest(status="arquivada")  # type: ignore[arg-type]

    with pytest.raises(ValidationError):
        UpdateQuestionStatusRequest(status="aberta", author_id=10)  # type: ignore[call-arg]


def test_question_public_response_strips_author_id_from_orm_object() -> None:
    """Serializar um objeto ORM `Question` via `QuestionPublicResponse` omite `author_id` e dados pessoais."""
    now = datetime.now(UTC)
    question_orm = Question(
        id=42,
        session_id=7,
        author_id=999,
        content="Por que o SQLite usa modo WAL neste projeto?",
        status=QuestionStatus.ABERTA,
        created_at=now,
    )

    public = QuestionPublicResponse.model_validate(question_orm)
    dumped = public.model_dump()
    raw_json = public.model_dump_json()

    expected_keys = {
        "id",
        "session_id",
        "content",
        "status",
        "votes_count",
        "has_voted",
        "created_at",
    }
    assert set(dumped.keys()) == expected_keys
    assert "author_id" not in dumped
    assert "user_id" not in dumped
    assert "email" not in dumped
    assert "voters" not in dumped
    assert "999" not in raw_json
    assert dumped["votes_count"] == 0
    assert dumped["has_voted"] is False


def test_vote_toggle_response_contains_only_aggregate_and_own_flag() -> None:
    """`VoteToggleResponse` expõe apenas question_id, votes_count e has_voted."""
    resp = VoteToggleResponse(question_id=10, votes_count=5, has_voted=True)
    dumped = resp.model_dump()
    assert set(dumped.keys()) == {"question_id", "votes_count", "has_voted"}
    assert "user_id" not in dumped
    assert "voters" not in dumped
