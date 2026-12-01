"""Testes unitários dos modelos ORM User e ClassroomSession."""

from pathlib import Path

import pytest
from sqlalchemy.exc import IntegrityError

from app.connections.database.session import (
    create_database_engine,
    create_session_factory,
    init_db,
)
from app.models.session import ClassroomSession
from app.models.user import User, UserRole


def test_user_and_classroom_session_persist_with_relationship(
    tmp_path: Path,
) -> None:
    """Persiste professor e sessão vinculada com IDs inteiros autoincrementais."""
    engine = create_database_engine(f"sqlite:///{(tmp_path / 'models.db').as_posix()}")
    init_db(engine)
    session_factory = create_session_factory(engine)

    try:
        with session_factory() as db:
            professor = User(
                email="docente@utfpr.edu.br",
                password_hash="argon2-hash-fake",
                role=UserRole.PROFESSOR,
            )
            db.add(professor)
            db.commit()
            db.refresh(professor)

            classroom = ClassroomSession(
                title="Aula 01 - Engenharia de Software",
                join_code="ABC234",
                professor_id=professor.id,
            )
            db.add(classroom)
            db.commit()
            db.refresh(classroom)

            assert isinstance(professor.id, int)
            assert isinstance(classroom.id, int)
            assert classroom.is_active is True
            assert classroom.closed_at is None
            assert classroom.professor.email == "docente@utfpr.edu.br"
            assert len(professor.sessions) == 1
    finally:
        engine.dispose()


def test_session_rejects_nonexistent_professor_foreign_key(tmp_path: Path) -> None:
    """PRAGMA foreign_keys=ON deve impedir sessão apontando para professor inexistente."""
    engine = create_database_engine(f"sqlite:///{(tmp_path / 'fk.db').as_posix()}")
    init_db(engine)
    session_factory = create_session_factory(engine)

    try:
        with session_factory() as db:
            orphan_session = ClassroomSession(
                title="Sessão Órfã",
                join_code="XYZ789",
                professor_id=9999,
            )
            db.add(orphan_session)
            with pytest.raises(IntegrityError):
                db.commit()
            db.rollback()
    finally:
        engine.dispose()


def test_unique_constraints_on_user_email_and_join_code(tmp_path: Path) -> None:
    """E-mail de usuário e `join_code` de sessão devem ser únicos no banco."""
    engine = create_database_engine(f"sqlite:///{(tmp_path / 'uniq.db').as_posix()}")
    init_db(engine)
    session_factory = create_session_factory(engine)

    try:
        with session_factory() as db:
            user1 = User(
                email="aluno@alunos.utfpr.edu.br",
                password_hash="hash1",
                role=UserRole.STUDENT,
            )
            db.add(user1)
            db.commit()

            user_dup = User(
                email="aluno@alunos.utfpr.edu.br",
                password_hash="hash2",
                role=UserRole.STUDENT,
            )
            db.add(user_dup)
            with pytest.raises(IntegrityError):
                db.commit()
            db.rollback()

            prof = User(
                email="prof@utfpr.edu.br",
                password_hash="hash3",
                role=UserRole.PROFESSOR,
            )
            db.add(prof)
            db.commit()

            s1 = ClassroomSession(
                title="Aula A",
                join_code="QWE456",
                professor_id=prof.id,
            )
            db.add(s1)
            db.commit()

            s2 = ClassroomSession(
                title="Aula B",
                join_code="QWE456",
                professor_id=prof.id,
            )
            db.add(s2)
            with pytest.raises(IntegrityError):
                db.commit()
            db.rollback()
    finally:
        engine.dispose()
