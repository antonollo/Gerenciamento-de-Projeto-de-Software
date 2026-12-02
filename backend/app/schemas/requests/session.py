"""Schemas de requisição para sessões de aula."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CreateSessionRequest(BaseModel):
    """Payload para criação de uma nova sessão de aula pelo professor."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=3, max_length=150)

    @field_validator("title", mode="before")
    @classmethod
    def strip_title(cls, value: object) -> object:
        """Remove espaços extras antes de validar o tamanho mínimo."""
        if isinstance(value, str):
            return value.strip()
        return value
