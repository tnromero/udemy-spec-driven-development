from datetime import date, timedelta

import pandas as pd

from src import executive_queries


def test_consultas_usam_periodo_sql_inclusivo_no_ultimo_dia(monkeypatch):
    chamadas = []

    def fake_execute(query, params):
        chamadas.append((query, params))
        return pd.DataFrame()

    monkeypatch.setattr(executive_queries, "execute_read_query", fake_execute)
    inicio = date(2026, 4, 1)
    final = date(2026, 4, 15)

    executive_queries.resumo_periodo.clear()
    executive_queries.evolucao_periodo.clear()
    executive_queries.desempenho_concessionarias.clear()
    executive_queries.desempenho_localidade.clear()

    executive_queries.resumo_periodo(inicio, final)
    executive_queries.evolucao_periodo(inicio, final)
    executive_queries.desempenho_concessionarias(inicio, final)
    executive_queries.desempenho_localidade(inicio, final)

    assert len(chamadas) == 4
    for query, params in chamadas:
        assert "data_venda" in query
        assert ":data_inicial" in query
        assert ":data_final_exclusiva" in query
        assert params["data_inicial"] == inicio
        assert params["data_final_exclusiva"] == final + timedelta(days=1)
    assert "LEFT JOIN vendas" in chamadas[2][0]
    assert "LEFT JOIN vendas" in chamadas[3][0]
    assert "COALESCE(SUM(v.valor_pago), 0)" in chamadas[2][0]
    assert "COUNT(v.id_concessionarias)" in chamadas[2][0]
