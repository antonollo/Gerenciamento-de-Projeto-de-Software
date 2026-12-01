"""Classe base declarativa do SQLAlchemy 2.x."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base ORM herdada por todos os modelos em `app/models/`."""
