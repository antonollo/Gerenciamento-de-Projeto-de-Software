"""Dependência FastAPI para fornecimento e encerramento de sessões SQLAlchemy."""

from collections.abc import Generator

from sqlalchemy.orm import Session

from app.connections.database.session import get_session_factory


def get_db() -> Generator[Session, None, None]:
    session_factory = get_session_factory()
    db = session_factory()
    try:
        yield db
    finally:
        db.close()
