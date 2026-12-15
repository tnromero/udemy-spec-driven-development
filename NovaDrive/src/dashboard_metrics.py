from calendar import monthrange
from datetime import date


def projecao_run_rate(faturamento_ate_hoje: float, hoje: date) -> float:
    dias_no_mes = monthrange(hoje.year, hoje.month)[1]
    return faturamento_ate_hoje / hoje.day * dias_no_mes


def eh_mes_corrente_completo(
    data_inicial: date,
    data_final: date,
    hoje: date,
) -> bool:
    return (
        data_inicial == date(hoje.year, hoje.month, 1)
        and data_final == hoje
    )


def formatar_moeda(valor: float) -> str:
    formatado = f"{valor:,.2f}"
    formatado = formatado.replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatado}"
