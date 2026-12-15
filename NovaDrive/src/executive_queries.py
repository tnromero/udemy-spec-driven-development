from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import streamlit as st

from src.database import execute_read_query


@st.cache_data(ttl=60)
def resumo_periodo(data_inicial: date, data_final: date) -> pd.DataFrame:
    query = """
        SELECT COALESCE(SUM(valor_pago), 0) AS faturamento,
               COUNT(id_concessionarias) AS quantidade_vendida
        FROM vendas
        WHERE data_venda >= :data_inicial
          AND data_venda < :data_final_exclusiva
    """
    return execute_read_query(
        query,
        {
            "data_inicial": data_inicial,
            "data_final_exclusiva": data_final + timedelta(days=1),
        },
    )


@st.cache_data(ttl=900)
def evolucao_periodo(data_inicial: date, data_final: date) -> pd.DataFrame:
    query = """
        SELECT DATE_TRUNC('day', data_venda)::date AS dia,
               COALESCE(SUM(valor_pago), 0) AS faturamento,
               COUNT(id_concessionarias) AS quantidade_vendida
        FROM vendas
        WHERE data_venda >= :data_inicial
          AND data_venda < :data_final_exclusiva
        GROUP BY DATE_TRUNC('day', data_venda)::date
        ORDER BY dia
    """
    return execute_read_query(
        query,
        {
            "data_inicial": data_inicial,
            "data_final_exclusiva": data_final + timedelta(days=1),
        },
    )


@st.cache_data(ttl=900)
def desempenho_concessionarias(
    data_inicial: date,
    data_final: date,
) -> pd.DataFrame:
    query = """
        SELECT c.id_concessionarias,
               c.concessionaria,
               COALESCE(SUM(v.valor_pago), 0) AS faturamento,
               COUNT(v.id_concessionarias) AS quantidade_vendida
        FROM concessionarias AS c
        LEFT JOIN vendas AS v
            ON v.id_concessionarias = c.id_concessionarias
           AND v.data_venda >= :data_inicial
           AND v.data_venda < :data_final_exclusiva
        GROUP BY c.id_concessionarias, c.concessionaria
        ORDER BY faturamento DESC, c.concessionaria
    """
    return execute_read_query(
        query,
        {
            "data_inicial": data_inicial,
            "data_final_exclusiva": data_final + timedelta(days=1),
        },
    )


@st.cache_data(ttl=900)
def desempenho_localidade(
    data_inicial: date,
    data_final: date,
) -> pd.DataFrame:
    query = """
        SELECT e.estado,
               c.cidade,
               COALESCE(SUM(v.valor_pago), 0) AS faturamento,
               COUNT(v.id_concessionarias) AS quantidade_vendida
        FROM concessionarias AS u
        INNER JOIN cidades AS c
            ON c.id_cidades = u.id_cidades
        INNER JOIN estados AS e
            ON e.id_estados = c.id_estados
        LEFT JOIN vendas AS v
            ON v.id_concessionarias = u.id_concessionarias
           AND v.data_venda >= :data_inicial
           AND v.data_venda < :data_final_exclusiva
        GROUP BY e.id_estados, e.estado, c.id_cidades, c.cidade
        ORDER BY e.estado, c.cidade
    """
    return execute_read_query(
        query,
        {
            "data_inicial": data_inicial,
            "data_final_exclusiva": data_final + timedelta(days=1),
        },
    )
