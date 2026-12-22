# Quant Trading Portfolio Suite

A Python toolkit for learning quantitative finance: Black-Scholes options pricing and Greeks, strategy backtesting, Value at Risk and Monte Carlo simulation, with a Flask dashboard and a JSON API.

[![tests](https://github.com/aryankori/quant-trading-portfolio-suite/actions/workflows/tests.yml/badge.svg)](https://github.com/aryankori/quant-trading-portfolio-suite/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![Dashboard: simulated fund growth against a benchmark, Monte Carlo paths and stress tests](docs/dashboard.png)

> **For education only.** The dashboard runs on sample and simulated data. It does not connect to a broker, and nothing here is financial advice.

## Why it exists

Options pricing, backtesting and risk metrics are usually taught one formula at a time. This project puts them in one small codebase, so you can read the formula in plain Python, call it through an API and see the result on a page.

## What is inside

| Area | What it does |
|---|---|
| Options pricing | Black-Scholes prices for European calls and puts with dividend yield, the Greeks (delta, gamma, vega, theta, rho), and implied volatility |
| Strategies | SMA and EMA, RSI, Bollinger Bands, and pairs trading with a rolling z-score and mean-reversion half-life |
| Backtesting | Runs a strategy over a price series with slippage and fees, and returns the equity curve |
| Machine learning | A random forest that predicts the direction of the next period |
| Portfolio | A long and short book with leverage and exposure limits |
| Risk | Historical VaR and CVaR, Sharpe, Sortino and Calmar ratios, maximum drawdown, stress tests, the Kelly criterion and Monte Carlo simulation |

## Install

Requirements: Python 3. CI uses Python 3.12.

```sh
git clone https://github.com/aryankori/quant-trading-portfolio-suite.git
cd quant-trading-portfolio-suite
python -m venv .venv
```

Activate the environment with `.venv\Scripts\activate` on Windows, or `source .venv/bin/activate` on macOS and Linux. Then:

```sh
pip install -r requirements.txt
```

## Usage

```sh
python app.py
```

Open http://127.0.0.1:5000 for the dashboard. The app starts in Flask debug mode, so run it on your own computer only.

Price an option that expires in 182 days:

```sh
curl -X POST http://127.0.0.1:5000/api/options/pricing -H "Content-Type: application/json" -d '{"S":100,"K":105,"days":182,"r":0.05,"sigma":0.25}'
```

```json
{"call_greeks":{"delta":0.4813,"gamma":0.022574,"rho":0.2102,"theta":-0.0251,"vega":0.2814},"call_price":5.98,"put_greeks":{"delta":-0.5187,"gamma":0.022574,"rho":-0.3005,"theta":-0.0111,"vega":0.2814},"put_price":8.39}
```

`S` is the share price, `K` the strike, `days` the time to expiry, `r` the interest rate and `sigma` the volatility. An optional `q` sets the dividend yield.

### API

| Method | Endpoint | What it does |
|---|---|---|
| `GET` | `/api/fund/summary` | Equity, exposure and stress tests of the sample fund |
| `POST` | `/api/fund/simulation` | Simulated fund growth and Monte Carlo paths |
| `GET` | `/api/screener` | Filters the sample stocks by sector and P/E ratio |
| `POST` | `/api/options/pricing` | Black-Scholes prices and Greeks |
| `POST` | `/api/options/payoff` | Payoff of an options strategy |
| `POST` | `/api/backtest` | Backtest on a simulated price series |
| `GET` | `/api/macro_signals` | Sample macro signals (fixed example values) |

## Project structure

```text
app.py                            Flask app and API routes
quant_engine/options_math.py      Black-Scholes, Greeks, implied volatility
quant_engine/max_dama_algos.py    indicators, pairs trading, backtester
quant_engine/ml_strategies.py     random forest direction model
quant_engine/portfolio.py         long and short book, fund simulator
quant_engine/risk_engine.py       VaR, ratios, stress tests, Kelly, Monte Carlo
quant_engine/macro_signals.py     sample macro signals
templates/, static/               dashboard page, CSS and JavaScript
test_quant_suite.py               tests
```

## Tests

```sh
pip install pytest
python -m pytest -q
```

The 6 tests cover options pricing, the portfolio book, stress tests, the backtester, pairs trading and the machine learning model.

## Tech stack

- Python, Flask
- NumPy, SciPy, scikit-learn
- Plain HTML, CSS and JavaScript for the dashboard

## Status

active. Everything above runs on sample or simulated data. There is no live market data feed.

## Licence

MIT, see [LICENSE](LICENSE).
