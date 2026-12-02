"""Rotas HTTP de participação em sessão: dúvidas anônimas, votação única e estados."""

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies.db import get_db
from app.models.question import QuestionStatus
from app.models.user import User, UserRole
from app.schemas.requests.question import (
    CreateQuestionRequest,
    UpdateQuestionStatusRequest,
)
from app.schemas.responses.question import QuestionPublicResponse, VoteToggleResponse
from app.security.permissions.rbac import get_current_user, require_role
from app.services.question_service import (
    QuestionNotFoundError,
    QuestionSort,
    create_question,
    list_session_questions,
    toggle_question_vote,
    update_question_status,
)
from app.services.session_service import (
    SessionClosedError,
    SessionForbiddenError,
    SessionNotFoundError,
)

router = APIRouter(
    prefix="/sessions/{session_id}/questions",
    tags=["questions"],
)


@router.post(
    "",
    response_model=QuestionPublicResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Envia uma dúvida anônima em uma sessão ativa (somente estudante)",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Token Bearer ausente, inválido ou expirado.",
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "Usuário autenticado não possui papel estudante.",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Sessão não encontrada.",
        },
        status.HTTP_409_CONFLICT: {
            "description": "Sessão já encerrada; não aceita novas dúvidas.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "description": "Texto vazio, fora dos limites (5–500 caracteres) ou campo extra proibido.",
        },
    },
)
def create_question_endpoint(
    session_id: int,
    payload: CreateQuestionRequest,
    db: Session = Depends(get_db),
    current_student: User = Depends(require_role(UserRole.STUDENT)),
) -> QuestionPublicResponse:
    """Cria uma dúvida anônima vinculada à sessão ativa e retorna apenas dados públicos."""
    try:
        question_view = create_question(
            db,
            session_id=session_id,
            student=current_student,
            content=payload.content,
        )
    except SessionNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except SessionClosedError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    return QuestionPublicResponse.model_validate(question_view)


@router.get(
    "",
    response_model=list[QuestionPublicResponse],
    status_code=status.HTTP_200_OK,
    summary="Lista as dúvidas anônimas da sessão ordenadas por apoio ou recência",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Token Bearer ausente, inválido ou expirado.",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Sessão não encontrada.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "description": "Parâmetros de ordenação (`sort`) ou filtro (`status`) inválidos.",
        },
    },
)
def list_questions_endpoint(
    session_id: int,
    sort: QuestionSort = Query(
        default=QuestionSort.VOTES,
        description="Ordenação da lista: `votes` (mais apoiadas primeiro) ou `recent` (mais recentes primeiro).",
    ),
    status_filter: QuestionStatus | Literal["all"] = Query(
        default="all",
        alias="status",
        description="Filtro opcional por estado: `all`, `aberta`, `visualizada` ou `resolvida`.",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[QuestionPublicResponse]:
    """Retorna as dúvidas da sessão sem qualquer dado pessoal do autor ou votantes."""
    parsed_status = None if status_filter == "all" else status_filter
    try:
        questions = list_session_questions(
            db,
            session_id=session_id,
            current_user=current_user,
            sort=sort,
            status_filter=parsed_status,
        )
    except SessionNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return [QuestionPublicResponse.model_validate(item) for item in questions]


@router.post(
    "/{question_id}/vote",
    response_model=VoteToggleResponse,
    status_code=status.HTTP_200_OK,
    summary="Alterna (adiciona ou remove) o apoio único do estudante na dúvida",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Token Bearer ausente, inválido ou expirado.",
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "Usuário autenticado não possui papel estudante.",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Sessão ou dúvida não encontrada na sessão informada.",
        },
        status.HTTP_409_CONFLICT: {
            "description": "Sessão já encerrada; não aceita novos votos ou remoções.",
        },
    },
)
def toggle_vote_endpoint(
    session_id: int,
    question_id: int,
    db: Session = Depends(get_db),
    current_student: User = Depends(require_role(UserRole.STUDENT)),
) -> VoteToggleResponse:
    """Registra ou remove o apoio único do estudante sem expor identidade de votantes."""
    try:
        vote_view = toggle_question_vote(
            db,
            session_id=session_id,
            question_id=question_id,
            student=current_student,
        )
    except (SessionNotFoundError, QuestionNotFoundError) as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except SessionClosedError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    return VoteToggleResponse.model_validate(vote_view)


@router.patch(
    "/{question_id}/status",
    response_model=QuestionPublicResponse,
    status_code=status.HTTP_200_OK,
    summary="Atualiza o estado da dúvida (somente professor criador da sessão)",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Token Bearer ausente, inválido ou expirado.",
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "Usuário não possui papel professor ou não é o criador da sessão.",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Sessão ou dúvida não encontrada na sessão informada.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "description": "Estado inválido fora de `{aberta, visualizada, resolvida}` ou campo extra proibido.",
        },
    },
)
def update_question_status_endpoint(
    session_id: int,
    question_id: int,
    payload: UpdateQuestionStatusRequest,
    db: Session = Depends(get_db),
    current_professor: User = Depends(require_role(UserRole.PROFESSOR)),
) -> QuestionPublicResponse:
    """Alterna o estado da dúvida entre `aberta`, `visualizada` e `resolvida`."""
    try:
        question_view = update_question_status(
            db,
            session_id=session_id,
            question_id=question_id,
            professor=current_professor,
            new_status=payload.status,
        )
    except (SessionNotFoundError, QuestionNotFoundError) as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except SessionForbiddenError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc

    return QuestionPublicResponse.model_validate(question_view)
