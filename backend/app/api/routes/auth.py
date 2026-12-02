"""Rotas HTTP de autenticação institucional e perfil do usuário."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies.db import get_db
from app.models.user import User
from app.schemas.requests.auth import LoginRequest, RegisterRequest
from app.schemas.responses.auth import TokenResponse, UserResponse
from app.security.auth.provider import AuthProvider
from app.security.permissions.rbac import get_auth_provider, get_current_user
from app.services.auth_service import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    InvalidInstitutionalDomainError,
    authenticate_user,
    register_student,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Auto-cadastro institucional de estudante",
    responses={
        status.HTTP_409_CONFLICT: {
            "description": "E-mail institucional já cadastrado.",
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "description": "Payload inválido, domínio fora de @alunos.utfpr.edu.br ou campo extra proibido.",
        },
    },
)
def register_student_endpoint(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
    auth_provider: AuthProvider = Depends(get_auth_provider),
) -> UserResponse:
    """Registra uma conta de estudante (`@alunos.utfpr.edu.br`)."""
    try:
        user = register_student(
            db,
            auth_provider,
            email=str(payload.email),
            password=payload.password,
        )
    except InvalidInstitutionalDomainError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        ) from exc
    except EmailAlreadyRegisteredError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    return UserResponse.model_validate(user)


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Login institucional (estudante ou professor)",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Credenciais inválidas (mensagem genérica sem enumeração de conta).",
        },
    },
)
def login_endpoint(
    payload: LoginRequest,
    db: Session = Depends(get_db),
    auth_provider: AuthProvider = Depends(get_auth_provider),
) -> TokenResponse:
    """Autentica credenciais institucionais e retorna o JWT Bearer."""
    try:
        access_token, user = authenticate_user(
            db,
            auth_provider,
            email=str(payload.email),
            password=payload.password,
        )
    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    return TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user),
    )


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Dados do usuário autenticado",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Token Bearer ausente, inválido ou expirado.",
        },
    },
)
def me_endpoint(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """Retorna os dados básicos do usuário autenticado via Bearer JWT."""
    return UserResponse.model_validate(current_user)
