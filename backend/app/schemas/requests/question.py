"""Schemas de requisição para envio de dúvidas anônimas e atualização de estado."""

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.question import QuestionStatus


class CreateQuestionRequest(BaseModel):
    """Payload de criação de dúvida anônima em uma sessão ativa."""

    model_config = ConfigDict(extra="forbid")

    content: str = Field(min_length=5, max_length=500)

    @field_validator("content", mode="before")
    @classmethod
    def strip_content(cls, value: object) -> object:
        """Remove espaços extras nas extremidades antes de validar tamanho mínimo."""
        if isinstance(value, str):
            return value.strip()
        return value


class UpdateQuestionStatusRequest(BaseModel):
    """Payload para alteração do estado da dúvida pelo professor criador."""

    model_config = ConfigDict(extra="forbid")

    status: QuestionStatus
