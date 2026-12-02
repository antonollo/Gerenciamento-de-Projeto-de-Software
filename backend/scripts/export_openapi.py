"""Exporta deterministicamente o contrato OpenAPI da aplicação para `docs/contracts/api/openapi.json`.

Uso (a partir de `backend/`):
    uv run python scripts/export_openapi.py
"""

import argparse
import json
import os
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_DIR.parent
DEFAULT_OUTPUT_PATH = REPO_ROOT / "docs" / "contracts" / "api" / "openapi.json"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# Permite exportar o schema mesmo em ambientes de CI sem `.env` local
os.environ.setdefault(
    "JWT_SECRET_KEY",
    "openapi-contract-export-placeholder-key",
)

from app.main import create_app  # noqa: E402


def export_openapi_schema(output_path: Path = DEFAULT_OUTPUT_PATH) -> Path:
    """Gera o dicionário `app.openapi()` e grava em JSON formatado e estável."""
    application = create_app()
    schema = application.openapi()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(schema, indent=2, ensure_ascii=False, sort_keys=False) + "\n"
    output_path.write_text(serialized, encoding="utf-8")
    return output_path


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Interpreta argumentos opcionais de linha de comando."""
    parser = argparse.ArgumentParser(
        description="Exporta o contrato OpenAPI validado para JSON.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help=f"Caminho de saída do arquivo JSON (padrão: {DEFAULT_OUTPUT_PATH}).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Ponto de entrada CLI do exportador de contrato."""
    args = parse_args(argv)
    written_path = export_openapi_schema(args.output.resolve())
    print(f"Contrato OpenAPI exportado com sucesso em: {written_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
