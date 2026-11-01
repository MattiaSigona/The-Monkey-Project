# -*- coding: utf-8 -*-
"""
Created on Wed Oct  7 14:16:32 2026

@author: matti
"""

# importing methods
from datetime import datetime
from class_benchmark_portfolio import Benchmark_portfolio
from class_fx_manager import FX_manager
from class_performance_metrics import Performance_metrics
from class_portfolio_aggregation import Portfolio_aggregation
from class_risk_metrics import Risk_metrics
from class_data_gathering import Data_gathering
from class_graphic_designer import Graphic_designer
from dateutil.relativedelta import relativedelta
import pandas as pd



def set_start_date(time_delta):

    end_date = datetime.today()

    start_date = end_date + relativedelta(years=-time_delta)

    start_date = start_date.strftime("%Y-%m-%d")

    end_date = end_date.strftime("%Y-%m-%d")

    return start_date, end_date


# setting portfolio composition

time_delta = 5
shares = [35, 140, 80, 200, 160, 180, 100]
tickers = ["TSLA", "UCG.MI", 'NVO', 'FFARM.AS', 'FXI', 'INDA', '3WHL.MI']
start_date, end_date = set_start_date(time_delta)
df_currencies = FX_manager().fx_series_download(start_date, end_date)

# =============================================================================
# 1. Monkeyfolio metrics
# =============================================================================

*_, df_ret_portfolio, df_weights, df_invested_amounts = Portfolio_aggregation(
    tickers, shares, start_date, end_date, df_currencies
).portfolio_metrics()

(
    volatilities,
    var,
    cvar,
    df_component_var,
    df_garman_comp_var,
    df_dd,
    mdd,
) = Risk_metrics(
    df_ret_portfolio, df_invested_amounts, df_weights
).portfolio_risk_metrics()

(
    cagr,
    sharpe_ratio,
    df_component_returns,
    calmar_ratio,
    sortino_ratio,
) = Performance_metrics(
    df_invested_amounts,
    df_ret_portfolio,
    df_weights,
    time_delta,
    volatilities.iloc[1, -1],
).portfolio_performance_metrics(
    df_ret_portfolio, mdd
)


# =============================================================================
# 2. Monkey benchmark metrics
# =============================================================================

# setting benchmark portfolio data

benchmark_tickers, benchmark_shares = Benchmark_portfolio(
    df_invested_amounts, df_currencies
).benchmark_portfolio_attributes()

# aggregation benchmark

(
    *_,
    df_ret_benchmark,
    df_weights_benchmark,
    df_invested_amounts_benchmark,
) = Portfolio_aggregation(
    benchmark_tickers, benchmark_shares, start_date, end_date, df_currencies
).portfolio_metrics()

# risk metrics benchmark
(
    volatilities_bench,
    var_bench,
    cvar_bench,
    _,
    _,
    df_dd_bench,
    mdd_bench,
) = Risk_metrics(
    df_ret_benchmark, df_invested_amounts_benchmark, df_weights_benchmark
).portfolio_risk_metrics()

# Cperformance metrics benchmark

(
    cagr_bench,
    sharpe_bench,
    _,
    calmar_bench,
    sortino_bench,
) = Performance_metrics(
    df_invested_amounts_benchmark,
    df_ret_benchmark,
    df_weights_benchmark,
    time_delta,
    volatilities_bench.iloc[1, -1],
).portfolio_performance_metrics(
    df_ret_benchmark, mdd_bench
)
    
# =============================================================================
# 4. Creation of summary dataframes
# =============================================================================

# summary df for risk mtrics

vol_yearly_portfolio = volatilities.loc["historical vol daily", "portfolio"]
vol_yearly_benchmark = volatilities_bench.loc[
    "historical vol daily", "portfolio"
]

risk_metrics_data = {
    "Historical vol": [
        vol_yearly_portfolio,
        vol_yearly_benchmark,
    ],
    "Value at Risk": [var, var_bench],
    "Conditional VaR": [cvar, cvar_bench],
    "Max Drawdown": [mdd, mdd_bench],
}

df_summary_risk = pd.DataFrame(
    risk_metrics_data, index = ["Monkeyfolio", "Monkey Benchmark"]
)

# summary df for performance metrics
performance_metrics_data = {
    "CAGR": [cagr, cagr_bench],
    "Sharpe Ratio": [sharpe_ratio, sharpe_bench],
    "Sortino Ratio": [sortino_ratio, sortino_bench],
    "Calmar Ratio": [calmar_ratio, calmar_bench],
}

df_summary_performance = pd.DataFrame(
    performance_metrics_data, index = ["Monkeyfolio", "Monkey Benchmark"]
)

# =============================================================================
# 5. Plots generation
# =============================================================================


# Inizializzazione della classe grafica
designer = Graphic_designer()

# --- 1. CONFRONTO PERFORMANCE: ANDAMENTO DEL CAPITALE INVESTITO ---
# Creiamo il DataFrame di unione usando l'indice temporale comune
df_plot_performance = pd.DataFrame(index=df_invested_amounts.index)
df_plot_performance["Monkeyfolio"] = df_invested_amounts["portfolio"]
df_plot_performance["Monkey Benchmark"] = df_invested_amounts_benchmark[
    "portfolio"
]

# Generazione e aggiornamento del layout per il grafico del capitale
fig_perf = designer.line_plot(
    df=df_plot_performance,
    plot_title="Andamento Storico del Capitale Investito",
    y_label="Valore (€)",
)
designer.layout_updater(fig_perf)


# --- 2. CONFRONTO RISCHIO: EVOLUZIONE DEI DRAWDOWN STORICI ---
# Creiamo il DataFrame di unione per l'analisi dei drawdown storici
df_plot_drawdown = pd.DataFrame(index=df_dd.index)
df_plot_drawdown["Monkeyfolio"] = df_dd["drawdown"]
df_plot_drawdown["Monkey Benchmark"] = df_dd_bench["drawdown"]

# Generazione e aggiornamento del layout per il grafico dei drawdown
fig_dd_plot = designer.line_plot(
    df=df_plot_drawdown,
    plot_title="Analisi Comparativa dei Drawdown Storici",
    y_label="Drawdown (%)",
)
designer.layout_updater(fig_dd_plot)


# --- 3. ASSET ALLOCATION (SOLO MONKEYFOLIO - COME RICHIESTO) ---
# Mostra la composizione percentuale dei titoli basata sui pesi dell'ultima riga
fig_pie = designer.pie_plot(
    df=df_weights, plot_title = "Asset allocation at last date - Monkeyfolio"
)
designer.layout_updater(fig_pie)


# --- 4. MATRICE DI CORRELAZIONE (SOLO MONKEYFOLIO - COME RICHIESTO) ---
# Calcola ed esegue la heatmap escludendo la colonna 'portfolio' aggregata
fig_heat = designer.correlation_heatmap(
    df=df_ret_portfolio[tickers],
    plot_title = "Correlation matrix",
)
designer.layout_updater(fig_heat)