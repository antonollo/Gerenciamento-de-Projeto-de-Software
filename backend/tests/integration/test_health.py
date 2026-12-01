"""Testes de integração do endpoint leve de saúde da API."""

from fastapi.testclient import TestClient


def test_health_endpoint_returns_200_ok(test_client: TestClient) -> None:
    """GET /api/v1/health deve responder 200 OK com payload enxuto."""
    response = test_client.get("/api/v1/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "UTFPR Engajamento API"
