"""Configuração central de logging da aplicação backend."""

import logging

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def setup_logging(level: str = "INFO") -> logging.Logger:
    """Configura o logger raiz da aplicação sem duplicar handlers."""
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    app_logger = logging.getLogger("app")
    app_logger.setLevel(numeric_level)

    if not app_logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(LOG_FORMAT))
        app_logger.addHandler(handler)

    app_logger.propagate = False
    return app_logger


def get_logger(name: str) -> logging.Logger:
    """Retorna um logger filho sob o namespace `app`."""
    return logging.getLogger(name)
