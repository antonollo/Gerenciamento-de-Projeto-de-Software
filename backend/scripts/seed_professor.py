"""CLI para provisionar contas docentes (`@utfpr.edu.br`) no banco local.

Uso (a partir de `backend/`):
    uv run python scripts/seed_professor.py --email docente@utfpr.edu.br --password "SenhaSegura123"
"""

import argparse
import sys
from pathlib import Path

# Garante que `backend/` esteja no sys.path mesmo quando chamado da raiz do repositório
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.connections.database.session import (  # noqa: E402
    dispose_engine,
    get_session_factory,
    init_db,
)
from app.core.config.settings import get_settings  # noqa: E402
from app.security.auth.local_provider import LocalInstitutionalAuthProvider  # noqa: E402
from app.services.auth_service import (  # noqa: E402
    EmailAlreadyRegisteredError,
    InvalidInstitutionalDomainError,
    WeakPasswordError,
    seed_professor,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Interpreta os argumentos da linha de comando."""
    parser = argparse.ArgumentParser(
        description="Provisiona uma conta institucional de professor (@utfpr.edu.br).",
    )
    parser.add_argument(
        "--email",
        required=True,
        help="E-mail institucional do professor (ex.: docente@utfpr.edu.br).",
    )
    parser.add_argument(
        "--password",
        required=True,
        help="Senha inicial do professor (mínimo de 8 caracteres).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Executa o provisionamento idempotente do professor."""
    args = parse_args(argv)
    settings = get_settings()
    auth_provider = LocalInstitutionalAuthProvider(
        secret_key=settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
        access_token_expire_minutes=settings.jwt_access_token_expire_minutes,
        allowed_student_domains=settings.allowed_student_domains,
        allowed_professor_domains=settings.allowed_professor_domains,
    )

    init_db()
    session_factory = get_session_factory()
    try:
        with session_factory() as db:
            professor, created = seed_professor(
                db,
                auth_provider,
                email=args.email,
                password=args.password,
            )
    except (
        InvalidInstitutionalDomainError,
        EmailAlreadyRegisteredError,
        WeakPasswordError,
    ) as exc:
        print(f"Erro ao provisionar professor: {exc}", file=sys.stderr)
        return 1
    finally:
        dispose_engine()

    if created:
        print(f"Professor criado com sucesso: {professor.email} (id={professor.id}).")
    else:
        print(f"Professor já cadastrado: {professor.email} (id={professor.id}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
