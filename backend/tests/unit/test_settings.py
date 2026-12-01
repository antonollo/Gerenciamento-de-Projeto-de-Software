"""Testes unitários das configurações centrais (fail-fast e padrões)."""

import pytest
from pydantic import ValidationError

from app.core.config.settings import Settings


def test_settings_fail_fast_when_jwt_secret_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Sem JWT_SECRET_KEY definida, a inicialização deve falhar imediatamente."""
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)  # type: ignore[call-arg]


def test_settings_loads_institutional_defaults(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Valida domínios UTFPR padrão e parâmetros de JWT/SQLite."""
    monkeypatch.setenv("JWT_SECRET_KEY", "segredo-super-seguro-para-teste-utfpr")

    settings = Settings(_env_file=None)  # type: ignore[call-arg]

    assert settings.jwt_algorithm == "HS256"
    assert settings.jwt_access_token_expire_minutes == 120
    assert "alunos.utfpr.edu.br" in settings.allowed_student_domains
    assert "utfpr.edu.br" in settings.allowed_professor_domains
    assert settings.sqlite_busy_timeout_ms == 5000
