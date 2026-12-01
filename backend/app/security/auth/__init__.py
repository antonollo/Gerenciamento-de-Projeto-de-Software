"""Interfaces e implementações de provedores de autenticação."""

from app.security.auth.local_provider import LocalInstitutionalAuthProvider
from app.security.auth.provider import (
    AuthError,
    AuthProvider,
    ExpiredTokenError,
    InvalidTokenError,
    TokenPayload,
)

__all__ = [
    "AuthError",
    "AuthProvider",
    "ExpiredTokenError",
    "InvalidTokenError",
    "LocalInstitutionalAuthProvider",
    "TokenPayload",
]
