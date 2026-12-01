"""Contrato `AuthProvider` para desacoplar autenticação local de futuro SSO UTFPR."""

from dataclasses import dataclass
from datetime import timedelta
from typing import Protocol

from app.models.user import UserRole


class AuthError(Exception):
    """Erro base da camada de autenticação."""


class InvalidTokenError(AuthError):
    """Token JWT ausente, malformado ou com assinatura inválida."""


class ExpiredTokenError(InvalidTokenError):
    """Token JWT válido na estrutura, mas já expirado."""


@dataclass(frozen=True, slots=True)
class TokenPayload:
    """Identidade mínima extraída de um token de acesso validado."""

    user_id: int
    email: str
    role: UserRole


class AuthProvider(Protocol):
    """Interface que qualquer provedor de autenticação (local ou SSO) deve cumprir."""

    def hash_password(self, password: str) -> str:
        """Gera um hash criptográfico seguro para armazenamento."""
        ...

    def verify_password(self, plain_password: str, password_hash: str) -> bool:
        """Compara uma senha em texto claro com seu hash armazenado."""
        ...

    def validate_email_domain(self, email: str, role: UserRole) -> bool:
        """Valida se o e-mail pertence a um domínio institucional aceito para o papel."""
        ...

    def create_access_token(
        self,
        *,
        user_id: int,
        email: str,
        role: UserRole,
        expires_delta: timedelta | None = None,
    ) -> str:
        """Emite um token de acesso assinado e com expiração definida."""
        ...

    def decode_access_token(self, token: str) -> TokenPayload:
        """Valida assinatura/expiração do token e retorna sua identidade."""
        ...
