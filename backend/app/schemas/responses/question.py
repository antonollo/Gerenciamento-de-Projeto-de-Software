"""Schemas de resposta estritamente públicos e anônimos para participação (Risco R2)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.question import QuestionStatus


class QuestionPublicResponse(BaseModel):
    """Representação pública de uma dúvida sem qualquer dado pessoal do autor ou votantes."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    session_id: int
    content: str
    status: QuestionStatus
    votes_count: int = 0
    has_voted: bool = False
    created_at: datetime


class VoteToggleResponse(BaseModel):
    """Resumo retornado após alternar (adicionar ou remover) o apoio único em uma dúvida."""

    model_config = ConfigDict(from_attributes=True)

    question_id: int
    votes_count: int
    has_voted: bool
