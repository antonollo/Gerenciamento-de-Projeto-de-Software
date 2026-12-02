"""Rotas HTTP para ciclo de vida e acesso a sessões de aula."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies.db import get_db
from app.models.user import User, UserRole
from app.schemas.requests.session import CreateSessionRequest
from app.schemas.responses.session import SessionJoinResponse, SessionResponse
from app.security.permissions.rbac import get_current_user, require_role
from app.services.session_service import (
    JoinCodeGenerationError,
    SessionClosedError,
    SessionForbiddenError,
    SessionNotFoundError,
    close_session,
    create_session,
    get_active_session_by_join_code,
    list_professor_sessions,
)

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post(
    "",
    response_model=SessionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Cria uma nova sessão de aula (somente professor)",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Token Bearer ausente, inválido ou expirado.",
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "Usuário autenticado não possui papel professor.",
        },
        status.HTTP_503_SERVICE_UNAVAILABLE: {
            "description": "Falha temporária ao gerar um join_code único.",
        },
    },
)
def create_session_endpoint(
    payload: CreateSessionRequest,
    db: Session = Depends(get_db),
    current_professor: User = Depends(require_role(UserRole.PROFESSOR)),
) -> SessionResponse:
    """Cria uma sessão ativa com `join_code` único para o professor autenticado."""
    try:
        classroom_session = create_session(
            db,
            professor=current_professor,
            title=payload.title,
        )
    except JoinCodeGenerationError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    return SessionResponse.model_validate(classroom_session)


@router.get(
    "",
    response_model=list[SessionResponse],
    status_code=status.HTTP_200_OK,
    summary="Lista as sessões criadas pelo professor autenticado",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Token Bearer ausente, inválido ou expirado.",
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "Usuário autenticado não possui papel professor.",
        },
    },
)
def list_sessions_endpoint(
    db: Session = Depends(get_db),
    current_professor: User = Depends(require_role(UserRole.PROFESSOR)),
) -> list[SessionResponse]:
    """Retorna as sessões do professor da mais recente para a mais antiga."""
    sessions = list_professor_sessions(db, professor=current_professor)
    return [SessionResponse.model_validate(item) for item in sessions]


@router.get(
    "/join/{join_code}",
    response_model=SessionJoinResponse,
    status_code=status.HTTP_200_OK,
    summary="Valida código curto e permite entrada na sessão ativa",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Token Bearer ausente, inválido ou expirado.",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Sessão não encontrada para o join_code informado.",
        },
        status.HTTP_410_GONE: {
            "description": "Sessão encontrada, porém já encerrada pelo professor.",
        },
    },
)
def join_session_endpoint(
    join_code: str,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> SessionJoinResponse:
    """Consulta a sessão pelo `join_code` e bloqueia entrada em sessões encerradas (410)."""
    try:
        classroom_session = get_active_session_by_join_code(
            db,
            join_code=join_code,
        )
    except SessionNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except SessionClosedError as exc:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail=str(exc),
        ) from exc

    return SessionJoinResponse.model_validate(classroom_session)


@router.patch(
    "/{session_id}/close",
    response_model=SessionResponse,
    status_code=status.HTTP_200_OK,
    summary="Encerra uma sessão de aula (somente professor proprietário)",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Token Bearer ausente, inválido ou expirado.",
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "Usuário não possui papel professor ou não é o criador da sessão.",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Sessão não encontrada.",
        },
    },
)
def close_session_endpoint(
    session_id: int,
    db: Session = Depends(get_db),
    current_professor: User = Depends(require_role(UserRole.PROFESSOR)),
) -> SessionResponse:
    """Encerra a sessão marcando `is_active=False` e preenchendo `closed_at`."""
    try:
        classroom_session = close_session(
            db,
            session_id=session_id,
            professor=current_professor,
        )
    except SessionNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except SessionForbiddenError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc

    return SessionResponse.model_validate(classroom_session)
