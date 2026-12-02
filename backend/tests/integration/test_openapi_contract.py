"""Testes de contrato validando SwaggerUI (`/docs`), metadados OpenAPI e sincronismo com `docs/contracts/api/`."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[3]
EXPORTED_OPENAPI_PATH = REPO_ROOT / "docs" / "contracts" / "api" / "openapi.json"
BASE_CONTRACT_SUMMARY_PATH = (
    REPO_ROOT / "docs" / "contracts" / "api" / "base-acesso-continuidade.md"
)
PARTICIPATION_CONTRACT_SUMMARY_PATH = (
    REPO_ROOT / "docs" / "contracts" / "api" / "modulo-participacao.md"
)

BASE_ENDPOINTS: dict[str, dict[str, set[str]]] = {
    "/api/v1/health": {
        "get": {"200"},
    },
    "/api/v1/auth/register": {
        "post": {"201", "409", "422"},
    },
    "/api/v1/auth/login": {
        "post": {"200", "401", "422"},
    },
    "/api/v1/auth/me": {
        "get": {"200", "401"},
    },
    "/api/v1/sessions": {
        "post": {"201", "401", "403", "422", "503"},
        "get": {"200", "401", "403"},
    },
    "/api/v1/sessions/join/{join_code}": {
        "get": {"200", "401", "404", "410", "422"},
    },
    "/api/v1/sessions/{session_id}/close": {
        "patch": {"200", "401", "403", "404", "422"},
    },
}

PARTICIPATION_ENDPOINTS: dict[str, dict[str, set[str]]] = {
    "/api/v1/sessions/{session_id}/questions": {
        "post": {"201", "401", "403", "404", "409", "422"},
        "get": {"200", "401", "404", "422"},
    },
    "/api/v1/sessions/{session_id}/questions/{question_id}/vote": {
        "post": {"200", "401", "403", "404", "409", "422"},
    },
    "/api/v1/sessions/{session_id}/questions/{question_id}/status": {
        "patch": {"200", "401", "403", "404", "422"},
    },
}

EXPECTED_ENDPOINTS: dict[str, dict[str, set[str]]] = {
    **BASE_ENDPOINTS,
    **PARTICIPATION_ENDPOINTS,
}


def test_swagger_ui_and_openapi_endpoint_are_accessible(
    test_client: TestClient,
) -> None:
    """`/docs` serve a interface SwaggerUI e `/openapi.json` entrega o schema OpenAPI 3.x."""
    docs_response = test_client.get("/docs")
    assert docs_response.status_code == 200
    assert "text/html" in docs_response.headers["content-type"]
    assert "Swagger UI" in docs_response.text

    openapi_response = test_client.get("/openapi.json")
    assert openapi_response.status_code == 200
    spec = openapi_response.json()
    assert spec["openapi"].startswith("3.")
    assert spec["info"]["version"] == "0.1.0"


def test_openapi_metadata_tags_security_and_documented_responses(
    test_client: TestClient,
) -> None:
    """Valida tags em minúsculo, Bearer JWT, cobertura de rotas e integridade dos schemas públicos."""
    spec = test_client.get("/openapi.json").json()

    # Tags globais padronizadas em minúsculo (incluindo `questions`)
    defined_tag_names = [tag["name"] for tag in spec.get("tags", [])]
    assert defined_tag_names == ["health", "auth", "sessions", "questions"]

    # Esquema de autenticação Bearer JWT documentado
    bearer_scheme = spec["components"]["securitySchemes"]["HTTPBearer"]
    assert bearer_scheme["type"] == "http"
    assert bearer_scheme["scheme"] == "bearer"
    assert bearer_scheme["bearerFormat"] == "JWT"

    # Todos os endpoints esperados existem, usam tags minúsculas e declaram status codes esperados
    paths = spec["paths"]
    assert set(paths.keys()) == set(EXPECTED_ENDPOINTS.keys())

    for path, methods in EXPECTED_ENDPOINTS.items():
        assert set(paths[path].keys()) == set(methods.keys())
        for method, expected_statuses in methods.items():
            operation = paths[path][method]
            assert operation.get("summary")
            op_tags = operation.get("tags", [])
            assert op_tags and all(tag == tag.lower() for tag in op_tags)
            assert expected_statuses.issubset(set(operation["responses"].keys()))

    # Nenhum schema exposto no contrato possui campo `password_hash`
    schemas = spec["components"]["schemas"]
    for schema_name, schema_def in schemas.items():
        props = schema_def.get("properties", {})
        assert "password_hash" not in props, (
            f"Campo sensível exposto no schema {schema_name}"
        )

    # Schemas públicos de participação refletem exatamente a fronteira de anonimato (Risco R2)
    question_props = set(schemas["QuestionPublicResponse"]["properties"].keys())
    assert question_props == {
        "id",
        "session_id",
        "content",
        "status",
        "votes_count",
        "has_voted",
        "created_at",
    }

    vote_props = set(schemas["VoteToggleResponse"]["properties"].keys())
    assert vote_props == {"question_id", "votes_count", "has_voted"}

    assert schemas["QuestionStatus"]["enum"] == ["aberta", "visualizada", "resolvida"]
    assert schemas["QuestionSort"]["enum"] == ["votes", "recent"]
    assert schemas["CreateQuestionRequest"]["additionalProperties"] is False
    assert schemas["UpdateQuestionStatusRequest"]["additionalProperties"] is False


def test_exported_openapi_json_and_summaries_exist_and_match_live_app(
    test_client: TestClient,
) -> None:
    """Garante que `openapi.json` e os guias de contrato estão válidos e sincronizados com `app.openapi()`."""
    assert EXPORTED_OPENAPI_PATH.is_file(), (
        "Arquivo docs/contracts/api/openapi.json não encontrado."
    )
    assert BASE_CONTRACT_SUMMARY_PATH.is_file(), (
        "Resumo docs/contracts/api/base-acesso-continuidade.md não encontrado."
    )
    assert PARTICIPATION_CONTRACT_SUMMARY_PATH.is_file(), (
        "Guia docs/contracts/api/modulo-participacao.md não encontrado."
    )

    exported_spec = json.loads(EXPORTED_OPENAPI_PATH.read_text(encoding="utf-8"))
    live_spec = test_client.get("/openapi.json").json()

    assert exported_spec == live_spec

    base_summary_text = BASE_CONTRACT_SUMMARY_PATH.read_text(encoding="utf-8")
    for endpoint_path in BASE_ENDPOINTS:
        assert endpoint_path in base_summary_text

    participation_summary_text = PARTICIPATION_CONTRACT_SUMMARY_PATH.read_text(
        encoding="utf-8"
    )
    for endpoint_path in PARTICIPATION_ENDPOINTS:
        assert endpoint_path in participation_summary_text
