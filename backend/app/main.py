"""Ponto de entrada da aplicação FastAPI."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.auth import router as auth_router
from app.api.routes.health import router as health_router
from app.api.routes.questions import router as questions_router
from app.api.routes.sessions import router as sessions_router
from app.connections.database.session import dispose_engine, init_db
from app.core.config.settings import Settings, get_settings
from app.core.logging.logger import get_logger, setup_logging


@asynccontextmanager
async def _lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Gerencia inicialização e encerramento de recursos da aplicação."""
    logger = get_logger("app.lifecycle")
    logger.info("Inicializando banco de dados e recursos da aplicação.")
    init_db()
    try:
        yield
    finally:
        logger.info("Encerrando pool de conexões do banco de dados.")
        dispose_engine()


OPENAPI_TAGS = [
    {
        "name": "health",
        "description": "Verificação leve de disponibilidade operacional da API.",
    },
    {
        "name": "auth",
        "description": "Auto-cadastro discente (@alunos.utfpr.edu.br), login institucional e restauração de identidade via JWT.",
    },
    {
        "name": "sessions",
        "description": "Criação, listagem, ingresso por código curto (join_code) e encerramento de sessões de aula.",
    },
    {
        "name": "questions",
        "description": "Envio anônimo de dúvidas, listagem priorizada, apoio único (voto) e gestão de estados em sessões de aula.",
    },
]


def create_app(settings: Settings | None = None) -> FastAPI:
    """Fábrica principal da aplicação FastAPI."""
    cfg = settings or get_settings()
    setup_logging(cfg.log_level)

    application = FastAPI(
        title=cfg.app_name,
        version="0.1.0",
        description=(
            "API da Solução TIC para Engajamento de Alunos em Disciplinas da UTFPR."
        ),
        openapi_tags=OPENAPI_TAGS,
        lifespan=_lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(health_router, prefix="/api/v1")
    application.include_router(auth_router, prefix="/api/v1")
    application.include_router(sessions_router, prefix="/api/v1")
    application.include_router(questions_router, prefix="/api/v1")

    return application


app = create_app()
