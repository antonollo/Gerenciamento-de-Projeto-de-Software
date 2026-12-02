"""Regras de negócio de participação: dúvidas anônimas, votação única e estados."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from sqlalchemy import case, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.question import Question, QuestionStatus, Vote
from app.models.session import ClassroomSession
from app.models.user import User
from app.services.session_service import (
    SessionClosedError,
    SessionForbiddenError,
    SessionNotFoundError,
)


class QuestionNotFoundError(Exception):
    """Dúvida não encontrada na sessão informada."""


class QuestionSort(StrEnum):
    """Critérios suportados para ordenação da listagem de dúvidas."""

    VOTES = "votes"
    RECENT = "recent"


@dataclass(frozen=True, slots=True)
class QuestionView:
    """Projeção pública de uma dúvida calculada no serviço (sem `author_id`)."""

    id: int
    session_id: int
    content: str
    status: QuestionStatus
    votes_count: int
    has_voted: bool
    created_at: datetime


@dataclass(frozen=True, slots=True)
class VoteToggleView:
    """Resultado agregado da alternância de apoio único de um estudante."""

    question_id: int
    votes_count: int
    has_voted: bool


def _get_session_or_raise(db: Session, *, session_id: int) -> ClassroomSession:
    classroom_session = db.get(ClassroomSession, session_id)
    if classroom_session is None:
        raise SessionNotFoundError("Sessão não encontrada.")
    return classroom_session


def _get_question_in_session_or_raise(
    db: Session,
    *,
    session_id: int,
    question_id: int,
) -> Question:
    question = db.scalar(
        select(Question).where(
            Question.id == question_id,
            Question.session_id == session_id,
        )
    )
    if question is None:
        raise QuestionNotFoundError("Dúvida não encontrada nesta sessão.")
    return question


def create_question(
    db: Session,
    *,
    session_id: int,
    student: User,
    content: str,
) -> QuestionView:
    """Persiste uma dúvida anônima em uma sessão ativa com estado inicial `aberta`."""
    classroom_session = _get_session_or_raise(db, session_id=session_id)
    if not classroom_session.is_active:
        raise SessionClosedError(
            "Não é possível enviar dúvidas em uma sessão já encerrada."
        )

    question = Question(
        session_id=classroom_session.id,
        author_id=student.id,
        content=content.strip(),
        status=QuestionStatus.ABERTA,
    )
    db.add(question)
    db.commit()
    db.refresh(question)

    return QuestionView(
        id=question.id,
        session_id=question.session_id,
        content=question.content,
        status=question.status,
        votes_count=0,
        has_voted=False,
        created_at=question.created_at,
    )


def list_session_questions(
    db: Session,
    *,
    session_id: int,
    current_user: User,
    sort: QuestionSort = QuestionSort.VOTES,
    status_filter: QuestionStatus | None = None,
) -> list[QuestionView]:
    """Lista dúvidas de uma sessão em consulta única com `votes_count` e `has_voted`."""
    _get_session_or_raise(db, session_id=session_id)

    votes_count_expr = func.count(Vote.id).label("votes_count")
    has_voted_expr = func.coalesce(
        func.max(case((Vote.user_id == current_user.id, 1), else_=0)),
        0,
    ).label("has_voted")

    stmt = (
        select(Question, votes_count_expr, has_voted_expr)
        .outerjoin(Vote, Vote.question_id == Question.id)
        .where(Question.session_id == session_id)
        .group_by(Question.id)
    )

    if status_filter is not None:
        stmt = stmt.where(Question.status == status_filter)

    if sort == QuestionSort.VOTES:
        stmt = stmt.order_by(
            votes_count_expr.desc(),
            Question.created_at.desc(),
            Question.id.desc(),
        )
    else:
        stmt = stmt.order_by(
            Question.created_at.desc(),
            Question.id.desc(),
        )

    rows = db.execute(stmt).all()
    return [
        QuestionView(
            id=question.id,
            session_id=question.session_id,
            content=question.content,
            status=question.status,
            votes_count=int(votes_count),
            has_voted=bool(has_voted),
            created_at=question.created_at,
        )
        for question, votes_count, has_voted in rows
    ]


def toggle_question_vote(
    db: Session,
    *,
    session_id: int,
    question_id: int,
    student: User,
) -> VoteToggleView:
    """Alterna o voto único do estudante em uma dúvida de sessão ativa.

    Se o voto já existir, remove; caso contrário, insere. Caso ocorra colisão
    concorrente protegida por `UNIQUE(question_id, user_id)`, faz rollback e
    retorna o estado consolidado sem gerar erro 500 ou duplicidade.
    """
    classroom_session = _get_session_or_raise(db, session_id=session_id)
    if not classroom_session.is_active:
        raise SessionClosedError(
            "Não é possível votar em dúvidas de uma sessão já encerrada."
        )

    question = _get_question_in_session_or_raise(
        db,
        session_id=session_id,
        question_id=question_id,
    )

    existing_vote = db.scalar(
        select(Vote).where(
            Vote.question_id == question.id,
            Vote.user_id == student.id,
        )
    )

    if existing_vote is not None:
        db.delete(existing_vote)
        db.commit()
        has_voted = False
    else:
        db.add(Vote(question_id=question.id, user_id=student.id))
        try:
            db.commit()
            has_voted = True
        except IntegrityError:
            db.rollback()
            has_voted = (
                db.scalar(
                    select(Vote.id).where(
                        Vote.question_id == question.id,
                        Vote.user_id == student.id,
                    )
                )
                is not None
            )

    votes_count = int(
        db.scalar(select(func.count(Vote.id)).where(Vote.question_id == question.id))
        or 0
    )
    return VoteToggleView(
        question_id=question.id,
        votes_count=votes_count,
        has_voted=has_voted,
    )


def update_question_status(
    db: Session,
    *,
    session_id: int,
    question_id: int,
    professor: User,
    new_status: QuestionStatus,
) -> QuestionView:
    """Atualiza o estado da dúvida (`aberta`, `visualizada`, `resolvida`) pelo professor criador."""
    classroom_session = _get_session_or_raise(db, session_id=session_id)
    if classroom_session.professor_id != professor.id:
        raise SessionForbiddenError(
            "Apenas o professor criador da sessão pode alterar o estado das dúvidas."
        )

    question = _get_question_in_session_or_raise(
        db,
        session_id=session_id,
        question_id=question_id,
    )

    question.status = new_status
    db.commit()
    db.refresh(question)

    votes_count = int(
        db.scalar(select(func.count(Vote.id)).where(Vote.question_id == question.id))
        or 0
    )
    has_voted = (
        db.scalar(
            select(Vote.id).where(
                Vote.question_id == question.id,
                Vote.user_id == professor.id,
            )
        )
        is not None
    )

    return QuestionView(
        id=question.id,
        session_id=question.session_id,
        content=question.content,
        status=question.status,
        votes_count=votes_count,
        has_voted=has_voted,
        created_at=question.created_at,
    )
