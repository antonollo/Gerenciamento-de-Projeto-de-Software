"""Geração e normalização de códigos curtos de entrada (`join_code`)."""

import secrets

# Alfabeto sem caracteres visualmente ambíguos (remove 0/O e 1/I/L)
# para evitar erros de digitação quando o aluno lê o código no projetor da sala.
JOIN_CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def normalize_join_code(code: str) -> str:
    """Remove espaços nas extremidades e converte o código para maiúsculas."""
    return code.strip().upper()


def generate_join_code(length: int = 6) -> str:
    """Gera um código curto criptograficamente aleatório usando `JOIN_CODE_ALPHABET`."""
    if length < 1:
        raise ValueError("Tamanho inválido para código de acesso.")
    join_code = "".join(secrets.choice(JOIN_CODE_ALPHABET) for _ in range(length))
    return join_code
