"""Regras de negócio de criação, listagem, entrada e encerramento de sessões."""

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.session import ClassroomSession
from app.models.user import User
from app.utils.codes import generate_join_code, normalize_join_code


class SessionNotFoundError(Exception):
    """Sessão não encontrada para o identificador ou código informado."""


class SessionClosedError(Exception):
    """Sessão encontrada, porém já encerrada (`is_active=False`)."""


class SessionForbiddenError(Exception):
    """Operação negada porque o usuário não é o professor dono da sessão."""


class JoinCodeGenerationError(Exception):
    """Não foi possível gerar um `join_code` único após múltiplas tentativas."""


def _generate_unique_join_code(db: Session, *, max_attempts: int = 10) -> str:
    """Gera um `join_code` que ainda não exista na tabela `sessions`."""
    for _ in range(max_attempts):
        candidate = generate_join_code()
        exists = db.scalar(
            select(ClassroomSession.id).where(ClassroomSession.join_code == candidate)
        )
        if exists is None:
            return candidate
    raise JoinCodeGenerationError(
        "Falha ao gerar um código de sessão único após múltiplas tentativas."
    )


def create_session(
    db: Session,
    *,
    professor: User,
    title: str,
) -> ClassroomSession:
    """Cria uma sessão ativa vinculada ao professor autenticado."""
    join_code = _generate_unique_join_code(db)
    classroom_session = ClassroomSession(
        title=title.strip(),
        join_code=join_code,
        is_active=True,
        professor_id=professor.id,
    )
    db.add(classroom_session)
    db.commit()
    db.refresh(classroom_session)
    return classroom_session


def list_professor_sessions(
    db: Session,
    *,
    professor: User,
) -> list[ClassroomSession]:
    """Lista as sessões criadas pelo professor, ordenadas da mais recente para a mais antiga."""
    stmt = (
        select(ClassroomSession)
        .where(ClassroomSession.professor_id == professor.id)
        .order_by(ClassroomSession.created_at.desc(), ClassroomSession.id.desc())
    )
    return list(db.scalars(stmt).all())


def get_active_session_by_join_code(
    db: Session,
    *,
    join_code: str,
) -> ClassroomSession:
    """Busca uma sessão ativa pelo `join_code` (normalizado) para entrada de aluno."""
    norm_join_code = normalize_join_code(join_code)
    classroom_session = db.scalar(
        select(ClassroomSession).where(ClassroomSession.join_code == norm_join_code)
    )
    if not classroom_session:
        raise SessionNotFoundError("Sessão não encontrada.")
    if not classroom_session.is_active:
        raise SessionClosedError("Sessão já foi encerrada.")
    return classroom_session


def close_session(
    db: Session,
    *,
    session_id: int,
    professor: User,
) -> ClassroomSession:
    """Encerra uma sessão de aula garantindo que apenas o professor dono possa fazê-lo."""
    classroom_session = db.get(ClassroomSession, session_id)
    if not classroom_session:
        raise SessionNotFoundError("Sessão não encontrada.")
    if classroom_session.professor_id != professor.id:
        raise SessionForbiddenError(
            "Apenas o professor criador pode encerrar esta sessão."
        )
    if classroom_session.is_active:
        classroom_session.is_active = False
        classroom_session.closed_at = datetime.now(UTC)
    db.commit()
    db.refresh(classroom_session)
    return classroom_session
