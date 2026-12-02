"""Testes unitários dos modelos ORM Question, QuestionStatus e Vote."""

from pathlib import Path

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError

from app.connections.database.session import (
    create_database_engine,
    create_session_factory,
    init_db,
)
from app.models.question import Question, QuestionStatus, Vote
from app.models.session import ClassroomSession
from app.models.user import User, UserRole


def test_questions_and_votes_tables_created_and_persist_properly(
    tmp_path: Path,
) -> None:
    """`init_db` cria as tabelas `questions` e `votes` e persiste dúvida com status padrão `aberta`."""
    engine = create_database_engine(
        f"sqlite:///{(tmp_path / 'questions_models.db').as_posix()}"
    )
    init_db(engine)
    session_factory = create_session_factory(engine)

    try:
        table_names = set(inspect(engine).get_table_names())
        assert {"users", "sessions", "questions", "votes"}.issubset(table_names)

        with session_factory() as db:
            professor = User(
                email="prof@utfpr.edu.br",
                password_hash="hash-prof",
                role=UserRole.PROFESSOR,
            )
            student = User(
                email="aluno@alunos.utfpr.edu.br",
                password_hash="hash-student",
                role=UserRole.STUDENT,
            )
            db.add_all([professor, student])
            db.commit()

            classroom = ClassroomSession(
                title="Aula 03 - Padrões Arquiteturais",
                join_code="QST123",
                professor_id=professor.id,
            )
            db.add(classroom)
            db.commit()

            question = Question(
                session_id=classroom.id,
                author_id=student.id,
                content="Qual a diferença prática entre DTO e modelo ORM?",
            )
            db.add(question)
            db.commit()
            db.refresh(question)

            assert isinstance(question.id, int)
            assert question.status == QuestionStatus.ABERTA
            assert question.author_id == student.id
            assert question.session_id == classroom.id
            assert len(classroom.questions) == 1
    finally:
        engine.dispose()


def test_vote_enforces_unique_constraint_per_question_and_user(
    tmp_path: Path,
) -> None:
    """A constraint `UNIQUE(question_id, user_id)` impede voto duplicado do mesmo usuário."""
    engine = create_database_engine(
        f"sqlite:///{(tmp_path / 'votes_unique.db').as_posix()}"
    )
    init_db(engine)
    session_factory = create_session_factory(engine)

    try:
        with session_factory() as db:
            professor = User(
                email="docente@utfpr.edu.br",
                password_hash="hash-p",
                role=UserRole.PROFESSOR,
            )
            student1 = User(
                email="aluno1@alunos.utfpr.edu.br",
                password_hash="hash-s1",
                role=UserRole.STUDENT,
            )
            student2 = User(
                email="aluno2@alunos.utfpr.edu.br",
                password_hash="hash-s2",
                role=UserRole.STUDENT,
            )
            db.add_all([professor, student1, student2])
            db.commit()

            classroom = ClassroomSession(
                title="Aula 04 - Banco de Dados",
                join_code="VOT456",
                professor_id=professor.id,
            )
            db.add(classroom)
            db.commit()

            question = Question(
                session_id=classroom.id,
                author_id=student1.id,
                content="Como o SQLite garante unicidade em concorrência?",
            )
            db.add(question)
            db.commit()

            # Primeiro voto do student1 e voto do student2 são válidos
            db.add(Vote(question_id=question.id, user_id=student1.id))
            db.add(Vote(question_id=question.id, user_id=student2.id))
            db.commit()

            # Segundo voto do mesmo student1 na mesma dúvida deve falhar com IntegrityError
            db.add(Vote(question_id=question.id, user_id=student1.id))
            with pytest.raises(IntegrityError):
                db.commit()
            db.rollback()

            db.refresh(question)
            assert len(question.votes) == 2
    finally:
        engine.dispose()


def test_question_and_vote_reject_invalid_foreign_keys(tmp_path: Path) -> None:
    """PRAGMA foreign_keys=ON rejeita dúvidas ou votos com chaves estrangeiras inexistentes."""
    engine = create_database_engine(
        f"sqlite:///{(tmp_path / 'questions_fk.db').as_posix()}"
    )
    init_db(engine)
    session_factory = create_session_factory(engine)

    try:
        with session_factory() as db:
            orphan_question = Question(
                session_id=9999,
                author_id=9999,
                content="Dúvida apontando para sessão inexistente.",
            )
            db.add(orphan_question)
            with pytest.raises(IntegrityError):
                db.commit()
            db.rollback()

            orphan_vote = Vote(question_id=9999, user_id=9999)
            db.add(orphan_vote)
            with pytest.raises(IntegrityError):
                db.commit()
            db.rollback()
    finally:
        engine.dispose()
