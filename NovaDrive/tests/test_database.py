import pytest

from src.database import validate_read_query


@pytest.mark.parametrize(
    "query",
    [
        "INSERT INTO vendas (valor_pago) VALUES (100)",
        "UPDATE vendas SET valor_pago = 0",
        "DELETE FROM vendas",
        "DROP TABLE vendas",
        "SELECT * FROM vendas; DELETE FROM vendas",
    ],
)
def test_validate_read_query_rejeita_escrita(query):
    with pytest.raises(ValueError):
        validate_read_query(query)


@pytest.mark.parametrize(
    "query",
    [
        "SELECT COUNT(*) FROM vendas",
        "WITH totais AS (SELECT SUM(valor_pago) AS total FROM vendas) "
        "SELECT total FROM totais",
    ],
)
def test_validate_read_query_aceita_leitura(query):
    validate_read_query(query)
