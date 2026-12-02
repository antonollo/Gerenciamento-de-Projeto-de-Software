"""Schemas de requisição para autenticação institucional."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    """Payload de auto-cadastro de estudante.

    `extra="forbid"` rejeita explicitamente qualquer campo não previsto
    (como tentativa de enviar `role: "professor"`), retornando 422.
    """

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    """Payload de login institucional para estudantes e professores."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)
