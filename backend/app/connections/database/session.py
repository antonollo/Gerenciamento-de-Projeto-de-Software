"""Engine, eventos de conexão SQLite (WAL) e fábrica de sessões SQLAlchemy."""

from pathlib import Path
from typing import Any

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

from app.connections.database.base import Base
from app.core.config.settings import get_settings

_engine: Engine | None = None
_session_factory: sessionmaker[Session] | None = None


def _ensure_sqlite_parent_dir(database_url: str) -> None:
    """Garante que o diretório do arquivo SQLite exista antes de abrir a engine."""
    url = make_url(database_url)
    if url.get_backend_name() != "sqlite":
        return

    db_path = url.database
    if not db_path or db_path == ":memory:":
        return

    Path(db_path).parent.mkdir(parents=True, exist_ok=True)


def _configure_sqlite_connection(
    dbapi_connection: Any,
    _connection_record: Any,
    busy_timeout_ms: int,
) -> None:

    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute(f"PRAGMA busy_timeout={int(busy_timeout_ms)}")
    finally:
        cursor.close()


def create_database_engine(
    database_url: str,
    busy_timeout_ms: int = 5000,
) -> Engine:
    """Cria uma Engine SQLAlchemy 2.x configurada para a URL informada."""
    _ensure_sqlite_parent_dir(database_url)

    is_sqlite = make_url(database_url).get_backend_name() == "sqlite"
    connect_args = {"check_same_thread": False} if is_sqlite else {}

    engine = create_engine(
        database_url,
        connect_args=connect_args,
        pool_pre_ping=True,
    )

    if is_sqlite:
        event.listen(
            engine,
            "connect",
            lambda dbapi_conn, conn_record: _configure_sqlite_connection(
                dbapi_conn,
                conn_record,
                busy_timeout_ms,
            ),
        )

    return engine


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Cria uma fábrica `sessionmaker` padrão (sem expirar objetos no commit)."""
    return sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )


def get_engine() -> Engine:
    """Retorna (ou inicializa sob demanda) a Engine principal da aplicação."""
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_database_engine(
            database_url=settings.database_url,
            busy_timeout_ms=settings.sqlite_busy_timeout_ms,
        )
    return _engine


def get_session_factory() -> sessionmaker[Session]:
    """Retorna (ou inicializa sob demanda) a fábrica de sessões principal."""
    global _session_factory
    if _session_factory is None:
        _session_factory = create_session_factory(get_engine())
    return _session_factory


def init_db(engine: Engine | None = None) -> None:
    """Cria todas as tabelas registradas em `Base.metadata`."""
    # Importa modelos para garantir registro das tabelas em Base.metadata
    import app.models  # noqa: F401

    target_engine = engine or get_engine()
    Base.metadata.create_all(bind=target_engine)


def dispose_engine() -> None:
    """Encerra o pool de conexões e limpa o cache interno de engine/sessão."""
    global _engine, _session_factory
    if _engine is not None:
        _engine.dispose()
    _engine = None
    _session_factory = None
