"""Endpoint de verificação leve de saúde da API."""

from fastapi import APIRouter, Depends

from app.core.config.settings import Settings, get_settings
from app.schemas.responses.health import HealthResponse

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Verifica a disponibilidade da API",
)
def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """Retorna status leve indicando que a aplicação está operacional."""
    return HealthResponse(status="ok", service=settings.app_name)
