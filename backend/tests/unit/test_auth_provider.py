"""Testes unitários do LocalInstitutionalAuthProvider (hash, JWT e domínios UTFPR)."""

from datetime import timedelta

import pytest

from app.models.user import UserRole
from app.security.auth.local_provider import LocalInstitutionalAuthProvider
from app.security.auth.provider import ExpiredTokenError, InvalidTokenError


@pytest.fixture
def provider() -> LocalInstitutionalAuthProvider:
    return LocalInstitutionalAuthProvider(
        secret_key="segredo-jwt-super-seguro-para-testes-utfpr",
        algorithm="HS256",
        access_token_expire_minutes=60,
        allowed_student_domains=["alunos.utfpr.edu.br"],
        allowed_professor_domains=["utfpr.edu.br"],
    )


def test_password_hash_and_verification(
    provider: LocalInstitutionalAuthProvider,
) -> None:
    """Hash Argon2id não deve expor texto plano e deve validar corretamente."""
    raw_password = "MinhaSenhaSegura123"
    hashed = provider.hash_password(raw_password)

    assert hashed != raw_password
    assert hashed.startswith("$argon2")
    assert provider.verify_password(raw_password, hashed) is True
    assert provider.verify_password("SenhaErrada123", hashed) is False


def test_jwt_create_and_decode_roundtrip(
    provider: LocalInstitutionalAuthProvider,
) -> None:
    """Token emitido deve decodificar preservando id, email e papel."""
    token = provider.create_access_token(
        user_id=7,
        email="Estudante@Alunos.UTFPR.edu.br",
        role=UserRole.STUDENT,
    )

    payload = provider.decode_access_token(token)
    assert payload.user_id == 7
    assert payload.email == "estudante@alunos.utfpr.edu.br"
    assert payload.role == UserRole.STUDENT


def test_jwt_rejects_expired_token(
    provider: LocalInstitutionalAuthProvider,
) -> None:
    """Token expirado deve levantar ExpiredTokenError."""
    expired_token = provider.create_access_token(
        user_id=1,
        email="prof@utfpr.edu.br",
        role=UserRole.PROFESSOR,
        expires_delta=timedelta(seconds=-10),
    )

    with pytest.raises(ExpiredTokenError):
        provider.decode_access_token(expired_token)


def test_jwt_rejects_tampered_or_wrong_secret_token(
    provider: LocalInstitutionalAuthProvider,
) -> None:
    """Token adulterado ou assinado com outra chave deve levantar InvalidTokenError."""
    other_provider = LocalInstitutionalAuthProvider(
        secret_key="outra-chave-completamente-diferente-1234",
    )
    foreign_token = other_provider.create_access_token(
        user_id=2,
        email="aluno@alunos.utfpr.edu.br",
        role=UserRole.STUDENT,
    )

    with pytest.raises(InvalidTokenError):
        provider.decode_access_token(foreign_token)

    with pytest.raises(InvalidTokenError):
        provider.decode_access_token("token.totalmente.invalido")


@pytest.mark.parametrize(
    ("email", "role", "expected"),
    [
        ("joao@alunos.utfpr.edu.br", UserRole.STUDENT, True),
        ("  MARIA@ALUNOS.UTFPR.EDU.BR  ", UserRole.STUDENT, True),
        ("prof@utfpr.edu.br", UserRole.PROFESSOR, True),
        ("prof@utfpr.edu.br", UserRole.STUDENT, False),
        ("joao@alunos.utfpr.edu.br", UserRole.PROFESSOR, False),
        ("externo@gmail.com", UserRole.STUDENT, False),
        ("atacante@falso-alunos.utfpr.edu.br", UserRole.STUDENT, False),
        ("atacante@sub.alunos.utfpr.edu.br", UserRole.STUDENT, False),
        ("@alunos.utfpr.edu.br", UserRole.STUDENT, False),
        ("sem-arroba-alunos.utfpr.edu.br", UserRole.STUDENT, False),
        ("a@b@alunos.utfpr.edu.br", UserRole.STUDENT, False),
    ],
)
def test_validate_email_domain_utfpr(
    provider: LocalInstitutionalAuthProvider,
    email: str,
    role: UserRole,
    expected: bool,
) -> None:
    """Validação de domínios UTFPR deve exigir correspondência exata (Lacuna 1)."""
    assert provider.validate_email_domain(email, role) is expected
