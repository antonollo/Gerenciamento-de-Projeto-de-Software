"""Dependências FastAPI para autenticação Bearer JWT e autorização RBAC."""

from collections.abc import Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.api.dependencies.db import get_db
from app.core.config.settings import Settings, get_settings
from app.models.user import User, UserRole
from app.security.auth.local_provider import LocalInstitutionalAuthProvider
from app.security.auth.provider import AuthProvider, InvalidTokenError

bearer_scheme = HTTPBearer(
    auto_error=False,
    bearerFormat="JWT",
    description="Token JWT emitido em `POST /api/v1/auth/login`.",
)


def get_auth_provider(
    settings: Settings = Depends(get_settings),
) -> AuthProvider:
    """Instancia o provedor de autenticação configurado para a aplicação."""
    return LocalInstitutionalAuthProvider(
        secret_key=settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
        access_token_expire_minutes=settings.jwt_access_token_expire_minutes,
        allowed_student_domains=settings.allowed_student_domains,
        allowed_professor_domains=settings.allowed_professor_domains,
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
    auth_provider: AuthProvider = Depends(get_auth_provider),
) -> User:
    """Extrai o Bearer token, valida o JWT e retorna o usuário persistido ou 401."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciais de autenticação ausentes.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        token_payload = auth_provider.decode_access_token(credentials.credentials)
    except InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de acesso inválido ou expirado.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    user = db.get(User, token_payload.user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário associado ao token não encontrado.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


def require_role(*allowed_roles: UserRole) -> Callable[..., User]:
    """Fábrica de dependência FastAPI que restringe o acesso aos papéis informados."""

    def _role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permissão insuficiente para esta operação",
            )
        else:
            return current_user

    return _role_checker
