"""Testes unitários da camada de conexão SQLite (WAL, PRAGMAs, reconexão e get_db)."""

from pathlib import Path

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.dependencies.db import get_db
from app.connections.database.session import (
    create_database_engine,
    dispose_engine,
    init_db,
)
from app.core.config.settings import get_settings


def test_sqlite_enables_wal_foreign_keys_and_busy_timeout(tmp_path: Path) -> None:
    """Toda conexão SQLite deve ativar WAL, foreign_keys e busy_timeout (Lacuna 1)."""
    db_file = tmp_path / "wal_check.db"
    engine = create_database_engine(
        database_url=f"sqlite:///{db_file.as_posix()}",
        busy_timeout_ms=3500,
    )

    try:
        with engine.connect() as conn:
            journal_mode = conn.execute(text("PRAGMA journal_mode")).scalar_one()
            foreign_keys = conn.execute(text("PRAGMA foreign_keys")).scalar_one()
            busy_timeout = conn.execute(text("PRAGMA busy_timeout")).scalar_one()

        assert str(journal_mode).lower() == "wal"
        assert foreign_keys == 1
        assert busy_timeout == 3500
    finally:
        engine.dispose()


def test_sqlite_initializes_and_reconnects(tmp_path: Path) -> None:
    """Banco SQLite deve inicializar o arquivo, persistir dados e reconectar."""
    db_file = tmp_path / "nested" / "reconnect.db"
    db_url = f"sqlite:///{db_file.as_posix()}"

    engine_first = create_database_engine(db_url)
    try:
        init_db(engine_first)
        assert db_file.exists()

        with engine_first.begin() as conn:
            conn.execute(
                text(
                    "CREATE TABLE IF NOT EXISTS health_probe "
                    "(id INTEGER PRIMARY KEY, label TEXT NOT NULL)"
                )
            )
            conn.execute(
                text("INSERT INTO health_probe (id, label) VALUES (1, 'ok')")
            )
    finally:
        engine_first.dispose()

    # Reconecta com uma engine nova apontando para o mesmo arquivo
    engine_second = create_database_engine(db_url)
    try:
        with engine_second.connect() as conn:
            label = conn.execute(
                text("SELECT label FROM health_probe WHERE id = 1")
            ).scalar_one()
            journal_mode = conn.execute(text("PRAGMA journal_mode")).scalar_one()

        assert label == "ok"
        assert str(journal_mode).lower() == "wal"
    finally:
        engine_second.dispose()


def test_get_db_yields_and_closes_session_even_on_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Dependência get_db deve fornecer Session funcional e fechá-la no finally (Lacuna 2)."""
    db_file = tmp_path / "dep_check.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file.as_posix()}")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-jwt-secret-key-with-at-least-32-chars")

    get_settings.cache_clear()
    dispose_engine()

    close_calls = 0
    original_close = Session.close

    def tracked_close(self: Session) -> None:
        nonlocal close_calls
        close_calls += 1
        original_close(self)

    monkeypatch.setattr(Session, "close", tracked_close)

    try:
        # Cenário 1: fluxo normal
        gen = get_db()
        db = next(gen)
        assert isinstance(db, Session)
        assert db.execute(text("SELECT 1")).scalar_one() == 1
        with pytest.raises(StopIteration):
            next(gen)
        assert close_calls == 1

        # Cenário 2: exceção durante o processamento da rota
        gen_err = get_db()
        _db_err = next(gen_err)
        with pytest.raises(RuntimeError, match="erro simulado"):
            gen_err.throw(RuntimeError("erro simulado"))
        assert close_calls == 2
    finally:
        dispose_engine()
        get_settings.cache_clear()
