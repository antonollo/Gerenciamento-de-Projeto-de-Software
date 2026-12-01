"""Modelo ORM de usuário institucional e enum de papéis (RBAC)."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum as SqlEnum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.connections.database.base import Base

if TYPE_CHECKING:
    from app.models.session import ClassroomSession


class UserRole(StrEnum):
    """Papéis suportados pelo controle de acesso da plataforma."""

    STUDENT = "student"
    PROFESSOR = "professor"


class User(Base):
    """Conta institucional (estudante ou professor) persistida em `users`."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        SqlEnum(
            UserRole,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
            native_enum=False,
            length=20,
        ),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )

    sessions: Mapped[list["ClassroomSession"]] = relationship(
        back_populates="professor",
    )
