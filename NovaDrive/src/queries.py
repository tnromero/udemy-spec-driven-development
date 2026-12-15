from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from src.database import execute_read_query


@st.cache_data(ttl=60)
def faturamento_periodo(data_inicial: date, data_final: date) -> pd.DataFrame:
    query = """
        SELECT COALESCE(SUM(valor_pago), 0) AS faturamento
        FROM vendas
        WHERE data_venda >= :data_inicial
          AND data_venda <= :data_final
    """
    return execute_read_query(
        query,
        {"data_inicial": data_inicial, "data_final": data_final},
    )


@st.cache_data(ttl=60)
def quantidade_vendida_periodo(
    data_inicial: date,
    data_final: date,
) -> pd.DataFrame:
    query = """
        SELECT COUNT(*) AS quantidade_vendida
        FROM vendas
        WHERE data_venda >= :data_inicial
          AND data_venda <= :data_final
    """
    return execute_read_query(
        query,
        {"data_inicial": data_inicial, "data_final": data_final},
    )


@st.cache_data(ttl=900)
def faturamento_por_concessionaria(
    data_inicial: date,
    data_final: date,
) -> pd.DataFrame:
    query = """
        SELECT c.id_concessionarias,
               c.concessionaria,
               COALESCE(SUM(v.valor_pago), 0) AS faturamento
        FROM vendas AS v
        INNER JOIN concessionarias AS c
            ON c.id_concessionarias = v.id_concessionarias
        WHERE v.data_venda >= :data_inicial
          AND v.data_venda <= :data_final
        GROUP BY c.id_concessionarias, c.concessionaria
        ORDER BY faturamento DESC
    """
    return execute_read_query(
        query,
        {"data_inicial": data_inicial, "data_final": data_final},
    )
