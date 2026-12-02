"""Schemas de resposta para autenticação e perfil do usuário."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.models.user import UserRole


class UserResponse(BaseModel):
    """Representação pública de usuário autenticado (nunca expõe `password_hash`)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: UserRole
    created_at: datetime


class TokenResponse(BaseModel):
    """Resposta de login contendo o token Bearer JWT e dados do usuário."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    user: UserResponse
