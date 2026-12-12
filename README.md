# Quant Trading Portfolio Suite

A self-contained quantitative trading and risk-management engine with a Flask web
dashboard. It implements the pricing, signal, portfolio, and risk machinery of a
small systematic hedge-fund desk: options pricing and Greeks, technical and
statistical-arbitrage strategies, an ML directional predictor, portfolio
accounting with leverage, and a full risk stack (VaR/CVaR, stress tests, Monte
Carlo), all behind a clean JSON API.

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.2%2B-000000?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![NumPy](https://img.shields.io/badge/NumPy-scientific-013243?style=flat-square&logo=numpy&logoColor=white)](https://numpy.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)
[![tests](https://github.com/aryankori/quant-trading-portfolio-suite/actions/workflows/tests.yml/badge.svg)](https://github.com/aryankori/quant-trading-portfolio-suite/actions/workflows/tests.yml)

> **Educational project.** This is a modelling and engineering demonstration, not
> investment advice and not a live trading system. See [Disclaimer](#disclaimer).

![Dashboard](docs/dashboard.png)

---

## Highlights

- **Options pricing**: Black-Scholes for European calls/puts with continuous
  dividend yield, the full Greek set (delta, gamma, vega, theta, rho), and
  **implied volatility** solved by Newton-Raphson with a grid-search fallback.
- **Signals & backtesting**: SMA/EMA, RSI, Bollinger Bands, and a
  **pairs-trading** model that estimates the hedge ratio by OLS, trades a rolling
  z-score, and measures mean-reversion half-life via an Ornstein-Uhlenbeck fit.
  The backtester models slippage and transaction fees and returns an equity curve.
- **Machine learning**: a `DirectionalPredictor` (random forest) that engineers
  momentum/volatility/SMA-distance features and predicts next-period direction.
- **Portfolio engine**: a leverage-aware long/short book (`HedgeFundPortfolioManager`)
  with exposure limits, cash/P&L accounting, and a fund-vs-benchmark simulator.
- **Risk engine**: historical **VaR** and **CVaR/Expected Shortfall**, Sharpe,
  Sortino, and Calmar ratios, maximum drawdown, scenario **stress tests**, the
  **Kelly criterion**, and a **Monte Carlo** terminal-value simulation.
- **Web dashboard + JSON API**: a Flask app exposing every engine over HTTP.

## Architecture

```
quant-trading-portfolio-suite/
├── app.py                       # Flask app + JSON API routes
├── quant_engine/
│   ├── options_math.py          # Black-Scholes, Greeks, implied volatility
│   ├── max_dama_algos.py        # SMA/EMA/RSI/Bollinger, pairs trading, backtester
│   ├── ml_strategies.py         # DirectionalPredictor (random forest)
│   ├── portfolio.py             # Leverage-aware long/short book + fund simulator
│   ├── risk_engine.py           # VaR/CVaR, Sharpe/Sortino/Calmar, stress, Kelly, MC
│   └── macro_signals.py         # Aggregated macro sentiment score
├── templates/index.html         # Dashboard UI
├── static/                      # CSS + JS front end
├── test_quant_suite.py          # Unit tests across every engine
└── requirements.txt
```

## Quickstart

```bash
git clone https://github.com/aryankori/quant-trading-portfolio-suite.git
cd quant-trading-portfolio-suite

python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:5000>. Set `FLASK_DEBUG=1` to enable Flask debug mode (off by default).

## API

| Method | Endpoint                | Purpose                                            |
| ------ | ----------------------- | -------------------------------------------------- |
| `GET`  | `/api/fund/summary`     | Current fund equity, exposure, and positions       |
| `POST` | `/api/fund/simulation`  | Simulate fund performance vs. an S&P 500 benchmark |
| `GET`  | `/api/screener`         | Factor-based instrument screener                   |
| `POST` | `/api/options/pricing`  | Black-Scholes price + Greeks for an option         |
| `POST` | `/api/options/payoff`   | Payoff diagram for a multi-leg strategy            |
| `POST` | `/api/backtest`         | Run a strategy backtest, return the equity curve   |
| `GET`  | `/api/macro_signals`    | Aggregated macro sentiment score                   |

**Example: price an option and get its Greeks**

```bash
curl -X POST http://127.0.0.1:5000/api/options/pricing \
  -H "Content-Type: application/json" \
  -d '{"S":100,"K":105,"T":0.5,"r":0.05,"sigma":0.25,"option_type":"call"}'
```

Response:

```json
{
  "call_price": 1.19,
  "put_price": 5.76,
  "call_greeks": {"delta": 0.2784, "gamma": 0.046837, "rho": 0.0219, "theta": -0.0438, "vega": 0.0962},
  "put_greeks": {"delta": -0.7216, "gamma": 0.046837, "rho": -0.064, "theta": -0.0294, "vega": 0.0962}
}
```

## Tests

```bash
pip install -r requirements.txt pytest
python -m pytest -q
```

The suite (11 tests) covers Black-Scholes and Greeks, the portfolio book, risk
metrics, stress testing, Kelly sizing, Monte Carlo, the Max-Dama backtester,
pairs trading, the ML predictor, macro signals, and a smoke test of the API.

## Tech stack

Python, Flask, NumPy, SciPy, scikit-learn

## Disclaimer

This project is for **education and demonstration only**. It uses simplified
models and sample data, does not connect to any brokerage, and must not be used
to make real investment decisions. Nothing here is financial advice.

## License

[MIT](LICENSE) © 2026 aryankori
