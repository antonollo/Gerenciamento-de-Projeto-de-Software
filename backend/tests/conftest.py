"""Fixtures e configuração compartilhada da suíte pytest do backend."""

import os
from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Garante segredo determinístico para importação da aplicação nos testes
os.environ.setdefault(
    "JWT_SECRET_KEY",
    "test-jwt-secret-key-with-at-least-32-chars",
)

from app.connections.database.session import dispose_engine  # noqa: E402
from app.core.config.settings import get_settings  # noqa: E402
from app.main import create_app  # noqa: E402


@pytest.fixture
def test_client(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Generator[TestClient, None, None]:
    """Cria um TestClient isolado usando um arquivo SQLite temporário."""
    db_file = tmp_path / "integration_test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file.as_posix()}")
    monkeypatch.setenv(
        "JWT_SECRET_KEY",
        "test-jwt-secret-key-with-at-least-32-chars",
    )

    get_settings.cache_clear()
    dispose_engine()

    app = create_app()
    with TestClient(app) as client:
        yield client

    dispose_engine()
    get_settings.cache_clear()
