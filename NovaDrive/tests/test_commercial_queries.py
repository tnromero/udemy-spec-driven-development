from datetime import date, timedelta

import pandas as pd
import pytest

from src import commercial_queries


def test_consultas_comerciais_aplicam_periodo_e_filtro_de_unidade(monkeypatch):
    chamadas = []

    def fake_execute(query, params=None):
        chamadas.append((query, params))
        return pd.DataFrame()

    monkeypatch.setattr(commercial_queries, "execute_read_query", fake_execute)
    inicio = date(2026, 6, 1)
    final = date(2026, 6, 30)
    unidades = (9, 3)

    commercial_queries.resumo_comercial.clear()
    commercial_queries.ranking_vendedores.clear()
    commercial_queries.modelos_vendidos.clear()
    commercial_queries.desempenho_concessionarias.clear()

    commercial_queries.resumo_comercial(inicio, final, unidades)
    commercial_queries.ranking_vendedores(inicio, final, unidades)
    commercial_queries.modelos_vendidos(inicio, final, unidades)
    commercial_queries.desempenho_concessionarias(inicio, final, unidades)

    assert len(chamadas) == 4
    for query, params in chamadas:
        assert ":data_inicial" in query
        assert ":data_final_exclusiva" in query
        assert params["data_inicial"] == inicio
        assert params["data_final_exclusiva"] == final + timedelta(days=1)
        assert "v.id_concessionarias IN" in query or (
            "c.id_concessionarias IN" in query
        )
        assert params["concessionaria_0"] == 3
        assert params["concessionaria_1"] == 9


def test_desconto_considera_venda_acima_da_tabela(monkeypatch):
    chamadas = []

    def fake_execute(query, params=None):
        chamadas.append(query)
        return pd.DataFrame()

    monkeypatch.setattr(commercial_queries, "execute_read_query", fake_execute)
    inicio = date(2026, 6, 1)
    final = date(2026, 6, 30)

    commercial_queries.resumo_comercial.clear()
    commercial_queries.ranking_vendedores.clear()
    commercial_queries.desempenho_concessionarias.clear()
    commercial_queries.resumo_comercial(inicio, final)
    commercial_queries.ranking_vendedores(inicio, final)
    commercial_queries.desempenho_concessionarias(inicio, final)

    assert len(chamadas) == 3
    for query in chamadas:
        assert "ve.valor - v.valor_pago" in query or (
            "vei.valor - v.valor_pago" in query
        )
        assert "WHERE" in query
        assert "desconto > 0" not in query.lower()


def test_comparacao_mantem_concessionarias_sem_vendas(monkeypatch):
    captured = {}

    def fake_execute(query, params=None):
        captured["query"] = query
        return pd.DataFrame()

    monkeypatch.setattr(commercial_queries, "execute_read_query", fake_execute)
    commercial_queries.desempenho_concessionarias.clear()
    commercial_queries.desempenho_concessionarias(
        date(2026, 6, 1),
        date(2026, 6, 30),
    )

    assert "LEFT JOIN vendas" in captured["query"]
    assert "COALESCE(SUM(v.valor_pago), 0)" in captured["query"]


def test_consulta_rejeita_intervalo_invertido(monkeypatch):
    monkeypatch.setattr(
        commercial_queries,
        "execute_read_query",
        lambda query, params=None: pd.DataFrame(),
    )

    with pytest.raises(ValueError):
        commercial_queries.resumo_comercial(
            date(2026, 6, 30),
            date(2026, 6, 1),
        )
