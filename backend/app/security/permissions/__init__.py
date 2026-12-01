"""Dependências de autorização e controle de acesso baseado em papéis (RBAC)."""

from app.security.permissions.rbac import (
    get_auth_provider,
    get_current_user,
    require_role,
)

__all__ = ["get_auth_provider", "get_current_user", "require_role"]
