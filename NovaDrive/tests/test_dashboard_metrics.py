from datetime import date

from src.dashboard_metrics import (
    eh_mes_corrente_completo,
    formatar_moeda,
    projecao_run_rate,
)


def test_projecao_run_rate_calcula_fechamento_mensal():
    assert projecao_run_rate(1500, date(2026, 4, 15)) == 3000


def test_projecao_so_aparece_no_mes_corrente_ate_hoje():
    hoje = date(2026, 4, 15)

    assert eh_mes_corrente_completo(date(2026, 4, 1), hoje, hoje)
    assert not eh_mes_corrente_completo(date(2026, 4, 2), hoje, hoje)
    assert not eh_mes_corrente_completo(date(2026, 4, 1), date(2026, 4, 30), hoje)


def test_formatar_moeda_usa_padrao_brasileiro():
    assert formatar_moeda(1234.5) == "R$ 1.234,50"
