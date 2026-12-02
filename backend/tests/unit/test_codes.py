"""Testes unitários de geração e normalização de códigos curtos (`join_code`)."""

import pytest

from app.utils.codes import (
    JOIN_CODE_ALPHABET,
    generate_join_code,
    normalize_join_code,
)


def test_normalize_join_code_strips_and_uppercases() -> None:
    """Normalização deve remover espaços e converter para maiúsculas."""
    assert normalize_join_code("  ab7k9p \n") == "AB7K9P"
    assert normalize_join_code("Xy23Zm") == "XY23ZM"


def test_generate_join_code_default_length_and_alphabet() -> None:
    """Código padrão deve ter 6 caracteres pertencentes a `JOIN_CODE_ALPHABET`."""
    ambiguous_chars = {"0", "O", "1", "I", "L"}

    for _ in range(30):
        code = generate_join_code()
        assert len(code) == 6
        assert all(char in JOIN_CODE_ALPHABET for char in code)
        assert not (set(code) & ambiguous_chars)


def test_generate_join_code_custom_length() -> None:
    """Deve respeitar o tamanho customizado solicitado."""
    code = generate_join_code(length=10)
    assert len(code) == 10
    assert all(char in JOIN_CODE_ALPHABET for char in code)


def test_generate_join_code_produces_non_constant_values() -> None:
    """Múltiplas gerações não devem retornar sempre o mesmo código."""
    samples = {generate_join_code() for _ in range(15)}
    assert len(samples) > 1


@pytest.mark.parametrize("invalid_length", [0, -1, -6])
def test_generate_join_code_rejects_non_positive_length(invalid_length: int) -> None:
    """Deve rejeitar tamanho menor que 1 com ValueError."""
    with pytest.raises(ValueError):
        generate_join_code(length=invalid_length)
