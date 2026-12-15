from datetime import date

from src.queries import faturamento_periodo


def test_faturamento_periodo_e_cacheada(monkeypatch):
    captured = {}

    def fake_execute(query, params=None):
        captured["query"] = query
        captured["params"] = params
        return None

    monkeypatch.setattr("src.queries.execute_read_query", fake_execute)
    faturamento_periodo.clear()

    resultado = faturamento_periodo(date(2026, 1, 1), date(2026, 1, 31))

    assert resultado is None
    assert "FROM vendas" in captured["query"]
    assert "data_venda >= :data_inicial" in captured["query"]
    assert "data_venda <= :data_final" in captured["query"]
    assert captured["params"]["data_inicial"] == date(2026, 1, 1)
    assert captured["params"]["data_final"] == date(2026, 1, 31)
