"""
Dashboard de Criptomoedas
Utilizando a API pública da CoinGecko
"""

import os
from datetime import datetime

import pandas as pd
import plotly.express as px
import requests


# ==========================================================
# CONFIGURAÇÕES
# ==========================================================

URL_MERCADO = "https://api.coingecko.com/api/v3/coins/markets"

MOEDAS = [
    "bitcoin",
    "ethereum",
    "ripple",
    "solana",
    "cardano",
    "dogecoin"
]


# ==========================================================
# FUNÇÕES AUXILIARES
# ==========================================================

def limpar_tela():
    """Limpa a tela do terminal."""
    os.system("cls" if os.name == "nt" else "clear")


def mostrar_cabecalho():
    """Exibe o cabeçalho do dashboard."""

    print("=" * 90)
    print("                    💰 CRYPTO MARKET DASHBOARD")
    print("=" * 90)

    print(
        "\nConsulta realizada em:",
        datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    )


def formatar_moeda(valor):
    """Formata valores para o padrão brasileiro."""

    return (
        f"{valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


# ==========================================================
# API
# ==========================================================

def consultar_mercado():
    """Consulta o mercado atual."""

    parametros = {
        "vs_currency": "brl",
        "ids": ",".join(MOEDAS),
        "order": "market_cap_desc",
        "per_page": 10,
        "page": 1,
        "sparkline": False
    }

    response = requests.get(
        URL_MERCADO,
        params=parametros,
        timeout=10
    )

    response.raise_for_status()

    return response.json()


def consultar_historico(moeda="bitcoin", dias=180):
    """Consulta o histórico de preços."""

    url = f"https://api.coingecko.com/api/v3/coins/{moeda}/market_chart"

    parametros = {
        "vs_currency": "brl",
        "days": dias
    }

    response = requests.get(
        url,
        params=parametros,
        timeout=10
    )

    response.raise_for_status()

    return response.json()


# ==========================================================
# DASHBOARD
# ==========================================================

def mostrar_tabela(dados):
    """Exibe a tabela do mercado."""

    print("\nMercado Atual\n")

    print("-" * 90)

    print(
        f"{'MOEDA':<15}"
        f"{'PREÇO':>18}"
        f"{'VAR 24H':>14}"
        f"{'MARKET CAP':>28}"
    )

    print("-" * 90)

    for moeda in dados:

        print(
            f"{moeda['name']:<15}"
            f"{('R$ ' + formatar_moeda(moeda['current_price'])):>18}"
            f"{moeda['price_change_percentage_24h']:>13.2f}%"
            f"{('R$ ' + formatar_moeda(moeda['market_cap'])):>28}"
        )

    print("-" * 90)


def mostrar_historico(historico):
    """Exibe os 10 primeiros registros do histórico."""

    print("\nPrimeiros registros do histórico\n")

    print("-" * 45)
    print(f"{'DATA':<15}{'PREÇO':>20}")
    print("-" * 45)

    for registro in historico["prices"][:10]:

        timestamp = registro[0]
        preco = registro[1]

        data = datetime.fromtimestamp(timestamp / 1000)

        print(
            f"{data.strftime('%d/%m/%Y'):<15}"
            f"R$ {formatar_moeda(preco):>15}"
        )

    print("-" * 45)


# ==========================================================
# PANDAS
# ==========================================================

def criar_dataframe(historico):
    """Transforma o histórico em um DataFrame."""

    dados = []

    for registro in historico["prices"]:

        timestamp = registro[0]
        preco = registro[1]

        dados.append({
            "Data": datetime.fromtimestamp(timestamp / 1000),
            "Preço": preco
        })

    df = pd.DataFrame(dados)

    return df


# ==========================================================
# PLOTLY
# ==========================================================

def mostrar_grafico(df):
    """Gera um gráfico interativo."""

    fig = px.line(
        df,
        x="Data",
        y="Preço",
        title="📈 Bitcoin - Histórico dos Últimos 180 Dias",
        markers=False
    )

    fig.update_layout(

        template="plotly_dark",

        title_x=0.5,

        xaxis_title="Data",

        yaxis_title="Preço (R$)",

        hovermode="x unified",

        height=700
    )

    fig.update_traces(
        line=dict(width=3)
    )

    fig.show()


# ==========================================================
# MAIN
# ==========================================================

def main():

    limpar_tela()

    mostrar_cabecalho()

    print("\nConsultando mercado...\n")

    try:

        # Mercado atual
        dados = consultar_mercado()

        mostrar_tabela(dados)

        # Histórico
        historico = consultar_historico("bitcoin", 180)

        mostrar_historico(historico)

        # DataFrame
        df = criar_dataframe(historico)

        print("\nDataFrame criado com sucesso!\n")

        print(df.head())

        # Gráfico
        print("\nAbrindo gráfico...\n")

        mostrar_grafico(df)

    except requests.exceptions.RequestException as erro:

        print("\nErro ao acessar a API.")

        print(erro)

    except Exception as erro:

        print("\nOcorreu um erro inesperado.")

        print(erro)


# ==========================================================
# INÍCIO DO PROGRAMA
# ==========================================================

if __name__ == "__main__":
    main()