"""Regras de negócio de autenticação institucional e provisionamento docente."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.user import User, UserRole
from app.security.auth.provider import AuthProvider


class InvalidInstitutionalDomainError(Exception):
    """E-mail não pertence ao domínio institucional permitido para o papel."""


class EmailAlreadyRegisteredError(Exception):
    """Já existe uma conta cadastrada com o e-mail informado."""


class InvalidCredentialsError(Exception):
    """Credenciais inválidas (mensagem propositalmente genérica)."""


class WeakPasswordError(Exception):
    """Senha não atende ao requisito mínimo de segurança."""


def register_student(
    db: Session,
    auth_provider: AuthProvider,
    *,
    email: str,
    password: str,
) -> User:
    """Registra um novo estudante validando o domínio `@alunos.utfpr.edu.br`.

    O papel é fixado internamente como `UserRole.STUDENT` para impedir
    escalonamento de privilégio mesmo que a camada HTTP fosse burlada.
    """
    normalized_email = email.strip().lower()

    if not auth_provider.validate_email_domain(normalized_email, UserRole.STUDENT):
        raise InvalidInstitutionalDomainError(
            "Apenas e-mails institucionais de estudantes (@alunos.utfpr.edu.br) são permitidos."
        )

    existing_user = db.scalar(select(User).where(User.email == normalized_email))
    if existing_user is not None:
        raise EmailAlreadyRegisteredError("Este e-mail já está cadastrado.")

    user = User(
        email=normalized_email,
        password_hash=auth_provider.hash_password(password),
        role=UserRole.STUDENT,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise EmailAlreadyRegisteredError("Este e-mail já está cadastrado.") from exc

    db.refresh(user)
    return user


def authenticate_user(
    db: Session,
    auth_provider: AuthProvider,
    *,
    email: str,
    password: str,
) -> tuple[str, User]:
    """Autentica estudante ou professor e emite um JWT assinado.

    Retorna sempre a mesma exceção genérica em caso de e-mail inexistente ou
    senha incorreta para evitar enumeração de contas.
    """
    normalized_email = email.strip().lower()
    user = db.scalar(select(User).where(User.email == normalized_email))

    if user is None or not auth_provider.verify_password(password, user.password_hash):
        raise InvalidCredentialsError("E-mail ou senha inválidos.")

    access_token = auth_provider.create_access_token(
        user_id=user.id,
        email=user.email,
        role=user.role,
    )
    return access_token, user


def seed_professor(
    db: Session,
    auth_provider: AuthProvider,
    *,
    email: str,
    password: str,
) -> tuple[User, bool]:
    """Cria (de forma idempotente) uma conta docente com domínio `@utfpr.edu.br`.

    Returns:
        Tupla `(user, created)`: `created=True` quando o professor foi criado
        agora, ou `created=False` quando já existia como professor.
    """
    normalized_email = email.strip().lower()

    if not auth_provider.validate_email_domain(normalized_email, UserRole.PROFESSOR):
        raise InvalidInstitutionalDomainError(
            "Apenas e-mails institucionais docentes (@utfpr.edu.br) são permitidos."
        )

    if len(password) < 8:
        raise WeakPasswordError("A senha do professor deve ter pelo menos 8 caracteres.")

    existing_user = db.scalar(select(User).where(User.email == normalized_email))
    if existing_user is not None:
        if existing_user.role == UserRole.PROFESSOR:
            return existing_user, False
        raise EmailAlreadyRegisteredError(
            "Já existe uma conta não docente cadastrada com este e-mail."
        )

    professor = User(
        email=normalized_email,
        password_hash=auth_provider.hash_password(password),
        role=UserRole.PROFESSOR,
    )
    db.add(professor)
    db.commit()
    db.refresh(professor)
    return professor, True
