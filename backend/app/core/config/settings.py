"""Configurações centrais validadas via Pydantic Settings (fail-fast)."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações carregadas de variáveis de ambiente e arquivo `.env`."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Aplicação
    app_name: str = "UTFPR Engajamento API"
    app_env: str = "development"
    log_level: str = "INFO"

    # Banco de dados
    database_url: str = "sqlite:///./data/app.db"
    sqlite_busy_timeout_ms: int = Field(default=5000, ge=0)

    # Segurança / JWT (sem valor padrão: falha rápido se ausente)
    jwt_secret_key: str = Field(min_length=16)
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = Field(default=120, gt=0)

    # Domínios institucionais aceitos
    allowed_student_domains: list[str] = Field(
        default_factory=lambda: ["alunos.utfpr.edu.br"]
    )
    allowed_professor_domains: list[str] = Field(
        default_factory=lambda: ["utfpr.edu.br"]
    )

    # CORS
    cors_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ]
    )


@lru_cache
def get_settings() -> Settings:
    """Retorna a instância em cache das configurações da aplicação."""
    return Settings()
