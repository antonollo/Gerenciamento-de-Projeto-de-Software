"""Dependências FastAPI reutilizáveis entre rotas."""

from app.api.dependencies.db import get_db

__all__ = ["get_db"]
