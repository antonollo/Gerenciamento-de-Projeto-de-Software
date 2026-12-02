"""Modelos ORM da camada de persistência."""

from app.models.question import Question, QuestionStatus, Vote
from app.models.session import ClassroomSession
from app.models.user import User, UserRole

# Alias alinhado à nomenclatura do domínio na especificação
Session = ClassroomSession

__all__ = [
    "ClassroomSession",
    "Question",
    "QuestionStatus",
    "Session",
    "User",
    "UserRole",
    "Vote",
]
