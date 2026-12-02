"""Schemas de resposta para gerenciamento e entrada em sessões de aula."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SessionResponse(BaseModel):
    """Representação completa de uma sessão de aula para o professor."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    join_code: str
    is_active: bool
    professor_id: int
    created_at: datetime
    closed_at: datetime | None


class SessionJoinResponse(BaseModel):
    """Representação enxuta da sessão retornada ao entrar via `join_code`."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    join_code: str
    is_active: bool
