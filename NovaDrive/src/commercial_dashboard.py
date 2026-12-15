from __future__ import annotations

from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from src.commercial_queries import (
    desempenho_concessionarias,
    lista_concessionarias,
    modelos_vendidos,
    ranking_vendedores,
    resumo_comercial,
)
from src.dashboard_metrics import formatar_moeda
from src.database import friendly_database_error


def _carregar_dados(
    data_inicial: date,
    data_final: date,
    concessionarias: tuple[int, ...],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    try:
        return (
            resumo_comercial(data_inicial, data_final, concessionarias),
            ranking_vendedores(data_inicial, data_final, concessionarias),
            modelos_vendidos(data_inicial, data_final, concessionarias),
            desempenho_concessionarias(
                data_inicial,
                data_final,
                concessionarias,
            ),
        )
    except RuntimeError as exc:
        st.error(friendly_database_error(exc))
        st.stop()


def _valor_metrica(valor: object) -> float:
    return 0.0 if pd.isna(valor) else float(valor)


def _configurar_colunas_financeiras(
    frame: pd.DataFrame,
) -> dict[str, st.column_config.Column]:
    config: dict[str, st.column_config.Column] = {}
    for column in ("Faturamento", "Ticket médio", "Desconto médio"):
        if column in frame.columns:
            config[column] = st.column_config.NumberColumn(
                column,
                format="R$ %.2f",
            )
    if "Desconto médio (%)" in frame.columns:
        config["Desconto médio (%)"] = st.column_config.NumberColumn(
            "Desconto médio (%)",
            format="%.2f%%",
        )
    return config


def main() -> None:
    st.set_page_config(
        page_title="Análise Comercial | NovaDrive",
        page_icon="📈",
        layout="wide",
    )
    st.title("Análise Comercial")
    st.caption("Desempenho de vendedores, modelos e concessionárias")

    hoje = date.today()
    inicio_mes = date(hoje.year, hoje.month, 1)
    with st.sidebar:
        st.header("Filtros")
        periodo = st.date_input(
            "Período",
            value=(inicio_mes, hoje),
            min_value=date(2000, 1, 1),
            max_value=hoje,
            format="DD/MM/YYYY",
        )
        try:
            unidades = lista_concessionarias()
        except RuntimeError as exc:
            st.error(friendly_database_error(exc))
            st.stop()

        opcoes_unidades = {
            f"{row.id_concessionarias} - {row.concessionaria}":
                int(row.id_concessionarias)
            for row in unidades.itertuples(index=False)
        }
        selecao = st.multiselect(
            "Concessionárias",
            options=list(opcoes_unidades),
            help="Deixe vazio para incluir todas as concessionárias.",
        )

    if not isinstance(periodo, tuple) or len(periodo) != 2:
        st.info("Selecione as datas inicial e final para carregar o painel.")
        return
    data_inicial, data_final = periodo
    if data_inicial > data_final:
        st.error("A data inicial deve ser anterior ou igual à data final.")
        return

    ids_concessionarias = tuple(
        sorted(opcoes_unidades[label] for label in selecao)
    )
    resumo, vendedores, modelos, concessionarias = _carregar_dados(
        data_inicial,
        data_final,
        ids_concessionarias,
    )

    faturamento = _valor_metrica(resumo.iloc[0]["faturamento"])
    quantidade = int(resumo.iloc[0]["quantidade_vendida"])
    ticket_medio = _valor_metrica(resumo.iloc[0]["ticket_medio"])
    desconto_medio = _valor_metrica(resumo.iloc[0]["desconto_medio"])
    desconto_percentual = _valor_metrica(
        resumo.iloc[0]["desconto_percentual_medio"]
    )
    col_faturamento, col_quantidade, col_ticket, col_desconto = st.columns(4)
    col_faturamento.metric("Faturamento", formatar_moeda(faturamento))
    col_quantidade.metric(
        "Veículos vendidos",
        f"{quantidade:,}".replace(",", "."),
    )
    col_ticket.metric("Ticket médio", formatar_moeda(ticket_medio))
    col_desconto.metric(
        "Desconto médio",
        formatar_moeda(desconto_medio),
        help=f"Desconto médio de {desconto_percentual:.2f}% sobre o preço de tabela.",
    )
    st.caption(
        "Desconto = preço de tabela atual (`veiculos.valor`) menos valor pago. "
        "Valores negativos indicam venda acima da tabela; o banco não guarda "
        "histórico de preço dos veículos."
    )

    st.subheader("Ranking de vendedores")
    if vendedores.empty:
        st.info("Não há vendas no período e nas concessionárias selecionadas.")
    else:
        tabela_vendedores = vendedores.rename(
            columns={
                "id_vendedores": "ID",
                "vendedor": "Vendedor",
                "faturamento": "Faturamento",
                "quantidade_vendida": "Veículos vendidos",
                "ticket_medio": "Ticket médio",
                "desconto_medio": "Desconto médio",
                "desconto_percentual_medio": "Desconto médio (%)",
            }
        )
        st.dataframe(
            tabela_vendedores,
            hide_index=True,
            use_container_width=True,
            column_config=_configurar_colunas_financeiras(tabela_vendedores),
        )
        fig_vendedores = px.bar(
            tabela_vendedores,
            x="Faturamento",
            y="Vendedor",
            orientation="h",
            title="Faturamento por vendedor",
            hover_data=["Veículos vendidos"],
        )
        fig_vendedores.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_vendedores, use_container_width=True)

    st.subheader("Modelos vendidos")
    if modelos.empty:
        st.info("Não há modelos vendidos no período selecionado.")
    else:
        modelos_grafico = modelos.copy()
        modelos_grafico["Modelo"] = (
            modelos_grafico["id_veiculos"].astype(str)
            + " - "
            + modelos_grafico["modelo"]
        )
        fig_modelos = px.pie(
            modelos_grafico,
            names="Modelo",
            values="quantidade_vendida",
            title="Participação de cada modelo nas vendas",
            hover_data=["faturamento"],
        )
        st.plotly_chart(fig_modelos, use_container_width=True)

    st.subheader("Comparação entre concessionárias")
    if concessionarias.empty:
        st.info("Não há concessionárias disponíveis para comparar.")
    else:
        tabela_unidades = concessionarias.rename(
            columns={
                "id_concessionarias": "ID",
                "concessionaria": "Concessionária",
                "faturamento": "Faturamento",
                "quantidade_vendida": "Veículos vendidos",
                "ticket_medio": "Ticket médio",
                "desconto_medio": "Desconto médio",
                "desconto_percentual_medio": "Desconto médio (%)",
            }
        )
        tabela_unidades["Concessionária"] = (
            tabela_unidades["ID"].astype(str)
            + " - "
            + tabela_unidades["Concessionária"]
        )
        st.dataframe(
            tabela_unidades,
            hide_index=True,
            use_container_width=True,
            column_config=_configurar_colunas_financeiras(tabela_unidades),
        )
        col_faturamento, col_quantidade = st.columns(2)
        fig_faturamento = px.bar(
            tabela_unidades,
            x="Concessionária",
            y="Faturamento",
            title="Faturamento por concessionária",
        )
        fig_faturamento.update_layout(xaxis_tickangle=-35)
        col_faturamento.plotly_chart(
            fig_faturamento,
            use_container_width=True,
        )
        fig_quantidade = px.bar(
            tabela_unidades,
            x="Concessionária",
            y="Veículos vendidos",
            title="Veículos vendidos por concessionária",
        )
        fig_quantidade.update_layout(xaxis_tickangle=-35)
        col_quantidade.plotly_chart(
            fig_quantidade,
            use_container_width=True,
        )

    st.info(
        "Conversão de funil e veículos parados no pátio não são exibidos: "
        "o banco não contém dados de leads/visitas nem de estoque."
    )


if __name__ == "__main__":
    main()
