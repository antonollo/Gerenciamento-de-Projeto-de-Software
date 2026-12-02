"""Modelos ORM de dúvidas anônimas (`questions`) e apoios únicos (`votes`)."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import (
    DateTime,
    Enum as SqlEnum,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.connections.database.base import Base

if TYPE_CHECKING:
    from app.models.session import ClassroomSession


class QuestionStatus(StrEnum):
    """Estados explícitos do ciclo de vida de uma dúvida durante a aula (US07)."""

    ABERTA = "aberta"
    VISUALIZADA = "visualizada"
    RESOLVIDA = "resolvida"


class Question(Base):
    """Dúvida textual enviada por um estudante em uma sessão de aula.

    `author_id` existe exclusivamente na camada de persistência para integridade
    referencial e auditoria interna futura, jamais sendo serializado nos DTOs
    públicos de saída (fronteira de anonimato — Risco R2).
    """

    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("sessions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    author_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    content: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[QuestionStatus] = mapped_column(
        SqlEnum(
            QuestionStatus,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
            native_enum=False,
            length=20,
        ),
        default=QuestionStatus.ABERTA,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )

    session: Mapped["ClassroomSession"] = relationship(back_populates="questions")
    votes: Mapped[list["Vote"]] = relationship(
        back_populates="question",
        cascade="all, delete-orphan",
    )


class Vote(Base):
    """Registro de apoio único de um estudante a uma dúvida específica."""

    __tablename__ = "votes"
    __table_args__ = (
        UniqueConstraint("question_id", "user_id", name="uq_votes_question_user"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    question_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("questions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )

    question: Mapped["Question"] = relationship(back_populates="votes")
