from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import streamlit as st

from src.database import execute_read_query


def _period_and_dealership_filter(
    data_inicial: date,
    data_final: date,
    concessionarias: tuple[int, ...],
    alias: str,
) -> tuple[str, dict[str, object]]:
    if data_inicial > data_final:
        raise ValueError("A data inicial deve ser anterior à data final.")

    params: dict[str, object] = {
        "data_inicial": data_inicial,
        "data_final_exclusiva": data_final + timedelta(days=1),
    }
    predicate = ""
    ids = tuple(sorted(set(concessionarias)))
    if ids:
        placeholders = []
        for index, dealership_id in enumerate(ids):
            name = f"concessionaria_{index}"
            placeholders.append(f":{name}")
            params[name] = dealership_id
        predicate = (
            f" AND {alias}.id_concessionarias IN "
            f"({', '.join(placeholders)})"
        )
    return predicate, params


@st.cache_data(ttl=900)
def lista_concessionarias() -> pd.DataFrame:
    query = """
        SELECT id_concessionarias, concessionaria
        FROM concessionarias
        ORDER BY concessionaria, id_concessionarias
    """
    return execute_read_query(query)


@st.cache_data(ttl=900)
def resumo_comercial(
    data_inicial: date,
    data_final: date,
    concessionarias: tuple[int, ...] = (),
) -> pd.DataFrame:
    dealer_filter, params = _period_and_dealership_filter(
        data_inicial,
        data_final,
        concessionarias,
        "v",
    )
    query = f"""
        SELECT COALESCE(SUM(v.valor_pago), 0) AS faturamento,
               COUNT(v.id_vendas) AS quantidade_vendida,
               COALESCE(AVG(v.valor_pago), 0) AS ticket_medio,
               AVG(ve.valor - v.valor_pago) AS desconto_medio,
               AVG(
                   (ve.valor - v.valor_pago)
                   / NULLIF(ve.valor, 0) * 100
               ) AS desconto_percentual_medio
        FROM vendas AS v
        INNER JOIN veiculos AS ve
            ON ve.id_veiculos = v.id_veiculos
        WHERE v.data_venda >= :data_inicial
          AND v.data_venda < :data_final_exclusiva
          {dealer_filter}
    """
    return execute_read_query(query, params)


@st.cache_data(ttl=900)
def ranking_vendedores(
    data_inicial: date,
    data_final: date,
    concessionarias: tuple[int, ...] = (),
) -> pd.DataFrame:
    dealer_filter, params = _period_and_dealership_filter(
        data_inicial,
        data_final,
        concessionarias,
        "v",
    )
    query = f"""
        SELECT ve.id_vendedores,
               ve.nome AS vendedor,
               COALESCE(SUM(v.valor_pago), 0) AS faturamento,
               COUNT(v.id_vendas) AS quantidade_vendida,
               COALESCE(AVG(v.valor_pago), 0) AS ticket_medio,
               AVG(vei.valor - v.valor_pago) AS desconto_medio,
               AVG(
                   (vei.valor - v.valor_pago)
                   / NULLIF(vei.valor, 0) * 100
               ) AS desconto_percentual_medio
        FROM vendas AS v
        INNER JOIN vendedores AS ve
            ON ve.id_vendedores = v.id_vendedores
        INNER JOIN veiculos AS vei
            ON vei.id_veiculos = v.id_veiculos
        WHERE v.data_venda >= :data_inicial
          AND v.data_venda < :data_final_exclusiva
          {dealer_filter}
        GROUP BY ve.id_vendedores, ve.nome
        ORDER BY faturamento DESC, quantidade_vendida DESC, ve.nome
    """
    return execute_read_query(query, params)


@st.cache_data(ttl=900)
def modelos_vendidos(
    data_inicial: date,
    data_final: date,
    concessionarias: tuple[int, ...] = (),
) -> pd.DataFrame:
    dealer_filter, params = _period_and_dealership_filter(
        data_inicial,
        data_final,
        concessionarias,
        "v",
    )
    query = f"""
        SELECT vei.id_veiculos,
               vei.nome AS modelo,
               COUNT(v.id_vendas) AS quantidade_vendida,
               COALESCE(SUM(v.valor_pago), 0) AS faturamento
        FROM vendas AS v
        INNER JOIN veiculos AS vei
            ON vei.id_veiculos = v.id_veiculos
        WHERE v.data_venda >= :data_inicial
          AND v.data_venda < :data_final_exclusiva
          {dealer_filter}
        GROUP BY vei.id_veiculos, vei.nome
        ORDER BY quantidade_vendida DESC, vei.nome
    """
    return execute_read_query(query, params)


@st.cache_data(ttl=900)
def desempenho_concessionarias(
    data_inicial: date,
    data_final: date,
    concessionarias: tuple[int, ...] = (),
) -> pd.DataFrame:
    dealer_filter, params = _period_and_dealership_filter(
        data_inicial,
        data_final,
        concessionarias,
        "c",
    )
    query = f"""
        SELECT c.id_concessionarias,
               c.concessionaria,
               COALESCE(SUM(v.valor_pago), 0) AS faturamento,
               COUNT(v.id_vendas) AS quantidade_vendida,
               AVG(v.valor_pago) AS ticket_medio,
               AVG(ve.valor - v.valor_pago) AS desconto_medio,
               AVG(
                   (ve.valor - v.valor_pago)
                   / NULLIF(ve.valor, 0) * 100
               ) AS desconto_percentual_medio
        FROM concessionarias AS c
        LEFT JOIN vendas AS v
            ON v.id_concessionarias = c.id_concessionarias
           AND v.data_venda >= :data_inicial
           AND v.data_venda < :data_final_exclusiva
        LEFT JOIN veiculos AS ve
            ON ve.id_veiculos = v.id_veiculos
        WHERE 1 = 1
          {dealer_filter}
        GROUP BY c.id_concessionarias, c.concessionaria
        ORDER BY faturamento DESC, c.concessionaria
    """
    return execute_read_query(query, params)
