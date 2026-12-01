"""Provedor local de autenticação institucional UTFPR (Argon2id + JWT)."""

from datetime import UTC, datetime, timedelta

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError as PyJWTInvalidTokenError
from pwdlib import PasswordHash

from app.models.user import UserRole
from app.security.auth.provider import (
    ExpiredTokenError,
    InvalidTokenError,
    TokenPayload,
)


class LocalInstitutionalAuthProvider:
    """Implementação local do `AuthProvider` baseada em Argon2id e JWT HS256."""

    def __init__(
        self,
        *,
        secret_key: str,
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 120,
        allowed_student_domains: list[str] | None = None,
        allowed_professor_domains: list[str] | None = None,
    ) -> None:
        self._secret_key = secret_key
        self._algorithm = algorithm
        self._access_token_expire_minutes = access_token_expire_minutes
        self._allowed_student_domains = {
            domain.strip().lower()
            for domain in (allowed_student_domains or ["alunos.utfpr.edu.br"])
        }
        self._allowed_professor_domains = {
            domain.strip().lower()
            for domain in (allowed_professor_domains or ["utfpr.edu.br"])
        }
        self._password_hasher = PasswordHash.recommended()

    def hash_password(self, password: str) -> str:
        """Gera hash Argon2id com salt aleatório."""
        return self._password_hasher.hash(password)

    def verify_password(self, plain_password: str, password_hash: str) -> bool:
        """Verifica senha em tempo constante usando Argon2id."""
        try:
            return self._password_hasher.verify(plain_password, password_hash)
        except Exception:
            return False

    def validate_email_domain(self, email: str, role: UserRole) -> bool:
        """Valida se o domínio exato do e-mail é aceito para o papel informado."""
        email = email.strip().lower()
        email_split = email.split("@")
        if len(email_split) != 2:
            return False
        local_part, email_domain = email_split
        if not local_part:
            return False
        if role == UserRole.STUDENT and email_domain in self._allowed_student_domains:
            return True
        elif role == UserRole.PROFESSOR and email_domain in self._allowed_professor_domains:
            return True
        else:
            return False

    def create_access_token(
        self,
        *,
        user_id: int,
        email: str,
        role: UserRole,
        expires_delta: timedelta | None = None,
    ) -> str:
        """Emite JWT assinado contendo `sub`, `email`, `role`, `iat` e `exp`."""
        now = datetime.now(UTC)
        expire = now + (
            expires_delta
            if expires_delta is not None
            else timedelta(minutes=self._access_token_expire_minutes)
        )
        claims = {
            "sub": str(user_id),
            "email": email.strip().lower(),
            "role": role.value,
            "iat": int(now.timestamp()),
            "exp": int(expire.timestamp()),
        }
        return jwt.encode(claims, self._secret_key, algorithm=self._algorithm)

    def decode_access_token(self, token: str) -> TokenPayload:
        """Valida assinatura, expiração e claims obrigatórias do JWT."""
        try:
            payload = jwt.decode(
                token,
                self._secret_key,
                algorithms=[self._algorithm],
            )
        except ExpiredSignatureError as exc:
            raise ExpiredTokenError("Token expirado.") from exc
        except PyJWTInvalidTokenError as exc:
            raise InvalidTokenError("Token inválido.") from exc

        try:
            user_id = int(payload["sub"])
            email = str(payload["email"])
            role = UserRole(payload["role"])
        except (KeyError, TypeError, ValueError) as exc:
            raise InvalidTokenError("Claims inválidas no token.") from exc

        return TokenPayload(user_id=user_id, email=email, role=role)
