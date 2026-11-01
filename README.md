# The Monkey Project

Tool to backtest and compare stocks and ETF portfolios, using data downloaded via the Yahoo Finance API

## Requirements

- Python 3.9
- Libraries: pandas, numpy, statsmodels, yfinance, python-dateutil, datetime

## Structure

- `main.py` — scripts to run the tool, requires the input of data, calls every other scripts
- `class_benchmark_portfolio.py` - contains class to build a benchmark portfolio, no need to run separately
- `class_data_gathering.py` - contains class to gather data from API, no need to run separately
- `class_fx_manager.py` - contains class to convert data in a specific currency, no need to run separately
- `class_graphic_designer.py` - contains class to create plots, no need to run separately
- `class_performance_metrics.py` - contains class to compute performance metrics, no need to run separately
- `class_portfolio_aggregation.py` - contains class to aggregate data for portfolios, no need to run separately
- `class_returns.py` - contains class to compute returns, no need to run separately
- `class_risk_metrics.py` - contains class to compute risk metrics, no need to run separately

## Usage

```bash
python main.py
