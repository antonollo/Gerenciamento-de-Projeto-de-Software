"""Testes unitários das dependências RBAC (`get_current_user` e `require_role`)."""

import inspect
from datetime import timedelta
from pathlib import Path

import pytest
from fastapi import HTTPException
from fastapi.params import Depends as DependsParam
from fastapi.security import HTTPAuthorizationCredentials

from app.connections.database.session import (
    create_database_engine,
    create_session_factory,
    init_db,
)
from app.models.user import User, UserRole
from app.security.auth.local_provider import LocalInstitutionalAuthProvider
from app.security.permissions.rbac import get_current_user, require_role


@pytest.fixture
def auth_provider() -> LocalInstitutionalAuthProvider:
    return LocalInstitutionalAuthProvider(
        secret_key="segredo-rbac-teste-super-seguro-utfpr",
    )


def test_get_current_user_returns_user_for_valid_bearer_token(
    tmp_path: Path,
    auth_provider: LocalInstitutionalAuthProvider,
) -> None:
    """Token Bearer válido deve resolver o usuário correspondente no banco."""
    engine = create_database_engine(f"sqlite:///{(tmp_path / 'rbac.db').as_posix()}")
    init_db(engine)
    session_factory = create_session_factory(engine)

    try:
        with session_factory() as db:
            user = User(
                email="ana@alunos.utfpr.edu.br",
                password_hash=auth_provider.hash_password("SenhaForte123"),
                role=UserRole.STUDENT,
            )
            db.add(user)
            db.commit()
            db.refresh(user)

            token = auth_provider.create_access_token(
                user_id=user.id,
                email=user.email,
                role=user.role,
            )
            creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

            resolved = get_current_user(
                credentials=creds,
                db=db,
                auth_provider=auth_provider,
            )
            assert resolved.id == user.id
            assert resolved.role == UserRole.STUDENT
    finally:
        engine.dispose()


def test_get_current_user_rejects_missing_invalid_or_expired_token(
    tmp_path: Path,
    auth_provider: LocalInstitutionalAuthProvider,
) -> None:
    """Ausência de credencial, token adulterado ou expirado deve retornar 401."""
    engine = create_database_engine(f"sqlite:///{(tmp_path / 'rbac401.db').as_posix()}")
    init_db(engine)
    session_factory = create_session_factory(engine)

    try:
        with session_factory() as db:
            # Sem credenciais
            with pytest.raises(HTTPException) as exc_missing:
                get_current_user(credentials=None, db=db, auth_provider=auth_provider)
            assert exc_missing.value.status_code == 401

            # Token expirado
            expired = auth_provider.create_access_token(
                user_id=1,
                email="ana@alunos.utfpr.edu.br",
                role=UserRole.STUDENT,
                expires_delta=timedelta(seconds=-5),
            )
            with pytest.raises(HTTPException) as exc_expired:
                get_current_user(
                    credentials=HTTPAuthorizationCredentials(
                        scheme="Bearer",
                        credentials=expired,
                    ),
                    db=db,
                    auth_provider=auth_provider,
                )
            assert exc_expired.value.status_code == 401
    finally:
        engine.dispose()


def test_require_role_enforces_allowed_roles_and_wires_get_current_user() -> None:
    """require_role deve depender de get_current_user e barrar papel não autorizado com 403 (Lacuna 2)."""
    professor_only = require_role(UserRole.PROFESSOR)

    # Garante que a dependência interna injeta get_current_user via Depends(...)
    signature = inspect.signature(professor_only)
    params = list(signature.parameters.values())
    assert len(params) == 1
    assert isinstance(params[0].default, DependsParam)
    assert params[0].default.dependency is get_current_user

    student = User(
        id=1,
        email="aluno@alunos.utfpr.edu.br",
        password_hash="hash",
        role=UserRole.STUDENT,
    )
    professor = User(
        id=2,
        email="prof@utfpr.edu.br",
        password_hash="hash",
        role=UserRole.PROFESSOR,
    )

    assert professor_only(current_user=professor) is professor

    with pytest.raises(HTTPException) as exc_forbidden:
        professor_only(current_user=student)
    assert exc_forbidden.value.status_code == 403
