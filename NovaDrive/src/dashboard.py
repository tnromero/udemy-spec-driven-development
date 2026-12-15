from __future__ import annotations

from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from src.dashboard_metrics import (
    eh_mes_corrente_completo,
    formatar_moeda,
    projecao_run_rate,
)
from src.database import friendly_database_error
from src.executive_queries import (
    desempenho_concessionarias,
    desempenho_localidade,
    evolucao_periodo,
    resumo_periodo,
)


def _carregar_dados(
    data_inicial: date,
    data_final: date,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    try:
        return (
            resumo_periodo(data_inicial, data_final),
            evolucao_periodo(data_inicial, data_final),
            desempenho_concessionarias(data_inicial, data_final),
            desempenho_localidade(data_inicial, data_final),
        )
    except RuntimeError as exc:
        st.error(friendly_database_error(exc))
        st.stop()


def main() -> None:
    st.set_page_config(
        page_title="Dashboard Executivo | NovaDrive",
        page_icon="📊",
        layout="wide",
    )
    st.title("Dashboard Executivo")
    st.caption("Desempenho de vendas da rede de concessionárias")

    hoje = date.today()
    inicio_mes = date(hoje.year, hoje.month, 1)
    with st.sidebar:
        st.header("Período")
        periodo = st.date_input(
            "Selecione o intervalo",
            value=(inicio_mes, hoje),
            min_value=date(2000, 1, 1),
            max_value=hoje,
            format="DD/MM/YYYY",
        )

    if not isinstance(periodo, tuple) or len(periodo) != 2:
        st.info("Selecione as datas inicial e final para carregar o painel.")
        return

    data_inicial, data_final = periodo
    if data_inicial > data_final:
        st.error("A data inicial deve ser anterior ou igual à data final.")
        return

    resumo, evolucao, concessionarias, localidades = _carregar_dados(
        data_inicial,
        data_final,
    )
    faturamento = float(resumo.iloc[0]["faturamento"])
    quantidade = int(resumo.iloc[0]["quantidade_vendida"])
    ticket_medio = faturamento / quantidade if quantidade else 0.0

    col_faturamento, col_quantidade, col_ticket = st.columns(3)
    col_faturamento.metric("Faturamento", formatar_moeda(faturamento))
    col_quantidade.metric("Veículos vendidos", f"{quantidade:,}".replace(",", "."))
    col_ticket.metric("Ticket médio", formatar_moeda(ticket_medio))

    if eh_mes_corrente_completo(data_inicial, data_final, hoje):
        st.metric(
            "Projeção de fechamento do mês",
            formatar_moeda(projecao_run_rate(faturamento, hoje)),
            help=(
                "Estimativa simples por run-rate: faturamento acumulado "
                "dividido pelos dias decorridos e projetado para o mês todo. "
                "Não é uma previsão estatística."
            ),
        )
        st.caption(
            "Projeção simples (run-rate), não uma previsão estatística."
        )

    st.subheader("Evolução no período")
    if evolucao.empty:
        st.info("Não há vendas no período selecionado.")
    else:
        col_receita, col_volume = st.columns(2)
        grafico_faturamento = px.line(
            evolucao,
            x="dia",
            y="faturamento",
            title="Faturamento diário",
            labels={"dia": "Data", "faturamento": "Faturamento"},
        )
        grafico_quantidade = px.line(
            evolucao,
            x="dia",
            y="quantidade_vendida",
            title="Veículos vendidos por dia",
            labels={"dia": "Data", "quantidade_vendida": "Veículos"},
        )
        col_receita.plotly_chart(grafico_faturamento, use_container_width=True)
        col_volume.plotly_chart(grafico_quantidade, use_container_width=True)

    st.subheader("Desempenho por concessionária")
    comparacao = concessionarias.rename(
        columns={
            "concessionaria": "Concessionária",
            "faturamento": "Faturamento",
            "quantidade_vendida": "Veículos vendidos",
        }
    )
    comparacao["Concessionária"] = (
        comparacao["id_concessionarias"].astype(str)
        + " - "
        + comparacao["Concessionária"]
    )
    col_faturamento_unidades, col_volume_unidades = st.columns(2)
    grafico_faturamento_unidades = px.bar(
        comparacao,
        x="Concessionária",
        y="Faturamento",
        title="Faturamento por concessionária",
        hover_data=["Veículos vendidos"],
    )
    grafico_faturamento_unidades.update_layout(xaxis_tickangle=-35)
    col_faturamento_unidades.plotly_chart(
        grafico_faturamento_unidades,
        use_container_width=True,
    )
    grafico_volume_unidades = px.bar(
        comparacao,
        x="Concessionária",
        y="Veículos vendidos",
        title="Veículos vendidos por concessionária",
    )
    grafico_volume_unidades.update_layout(xaxis_tickangle=-35)
    col_volume_unidades.plotly_chart(
        grafico_volume_unidades,
        use_container_width=True,
    )

    st.subheader("Desempenho por cidade e estado")
    if localidades.empty:
        st.info("Não há dados de cidade/estado relacionados.")
    else:
        localidade_formatada = localidades.rename(
            columns={
                "estado": "Estado",
                "cidade": "Cidade",
                "faturamento": "Faturamento",
                "quantidade_vendida": "Veículos vendidos",
            }
        )
        grafico_localidades = px.bar(
            localidade_formatada,
            x="Cidade",
            y="Faturamento",
            color="Estado",
            title="Faturamento por cidade e estado",
            hover_data=["Veículos vendidos"],
        )
        st.plotly_chart(grafico_localidades, use_container_width=True)


if __name__ == "__main__":
    main()
