"""Schema de resposta para o endpoint de saúde da API."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Payload leve de verificação de disponibilidade da API."""

    status: str
    service: str
