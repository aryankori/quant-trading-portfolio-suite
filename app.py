from flask import Flask, render_template, jsonify, request
import numpy as np
import datetime

from quant_engine.options_math import (
    black_scholes_call,
    black_scholes_put,
    calculate_greeks,
    implied_volatility,
    calculate_strategy_payoff
)
from quant_engine.portfolio import HedgeFundPortfolioManager, simulate_quant_fund_performance
from quant_engine.max_dama_algos import (
    run_strategy_backtest,
    pairs_trading_zscore,
    calculate_sma,
    calculate_rsi,
    calculate_bollinger_bands
)
from quant_engine.ml_strategies import DirectionalPredictor
from quant_engine.risk_engine import (
    calculate_portfolio_risk_metrics,
    run_hedge_fund_stress_tests,
    kelly_criterion,
    run_monte_carlo_simulation
)
from quant_engine.macro_signals import get_prediction_market_macro_signals, get_educational_guides

app = Flask(__name__)

# Global Hedge Fund Portfolio Desk ($20,000 initial AUM)
fund_manager = HedgeFundPortfolioManager(initial_capital=20000.0, max_leverage=2.0)

# Pre-populate sample institutional positions
fund_manager.execute_order("NVDA", 40, 128.50, order_type="LONG", asset_class="Equities")
fund_manager.execute_order("AAPL", 25, 224.30, order_type="LONG", asset_class="Equities")
fund_manager.execute_order("SPY", 15, 540.00, order_type="SHORT", asset_class="Hedge Overlay")

# Institutional Screener Database (FinScreener style with Quant Factors)
SAMPLE_STOCKS = [
    {"symbol": "NVDA", "name": "NVIDIA Corp", "sector": "Semiconductors", "price": 128.50, "pe_ratio": 64.5, "beta": 1.75, "rsi": 68.1, "iv_rank": 78.4, "momentum_factor": 94.2, "market_cap_b": 3150.0},
    {"symbol": "AAPL", "name": "Apple Inc", "sector": "Technology", "price": 224.30, "pe_ratio": 33.8, "beta": 1.02, "rsi": 51.5, "iv_rank": 29.8, "momentum_factor": 62.1, "market_cap_b": 3420.0},
    {"symbol": "MSFT", "name": "Microsoft Corp", "sector": "Technology", "price": 448.90, "pe_ratio": 35.1, "beta": 0.89, "rsi": 55.4, "iv_rank": 33.1, "momentum_factor": 71.5, "market_cap_b": 3330.0},
    {"symbol": "RELIANCE", "name": "Reliance Industries", "sector": "Energy", "price": 2980.50, "pe_ratio": 26.4, "beta": 0.95, "rsi": 56.2, "iv_rank": 42.0, "momentum_factor": 58.0, "market_cap_b": 240.5},
    {"symbol": "TCS", "name": "Tata Consultancy", "sector": "Technology", "price": 4210.00, "pe_ratio": 31.2, "beta": 0.72, "rsi": 62.4, "iv_rank": 35.5, "momentum_factor": 64.8, "market_cap_b": 185.2},
    {"symbol": "HDFCBANK", "name": "HDFC Bank Ltd", "sector": "Banking", "price": 1640.25, "pe_ratio": 18.5, "beta": 1.10, "rsi": 44.8, "iv_rank": 68.0, "momentum_factor": 41.2, "market_cap_b": 150.8},
    {"symbol": "ICICIBANK", "name": "ICICI Bank Ltd", "sector": "Banking", "price": 1180.75, "pe_ratio": 17.2, "beta": 1.15, "rsi": 52.1, "iv_rank": 49.0, "momentum_factor": 53.4, "market_cap_b": 110.1}
]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/fund/summary", methods=["GET"])
def api_fund_summary():
    current_prices = {s["symbol"]: s["price"] for s in SAMPLE_STOCKS}
    current_prices["SPY"] = 540.00
    summary = fund_manager.get_fund_summary(current_prices)
    stress_tests = run_hedge_fund_stress_tests(summary["fund_equity"])
    
    return jsonify({
        "summary": summary,
        "stress_tests": stress_tests
    })

@app.route("/api/fund/simulation", methods=["POST"])
def api_fund_simulation():
    data = request.json or {}
    initial_aum = float(data.get("initial_aum", 20000))
    months = int(data.get("months", 36))
    annual_return = float(data.get("annual_return", 22.0)) / 100.0
    volatility = float(data.get("volatility", 12.0)) / 100.0
    
    fund_perf = simulate_quant_fund_performance(initial_aum, months, annual_return, volatility)
    mc_perf = run_monte_carlo_simulation(initial_aum, annual_return, volatility, time_years=months/12.0)
    
    return jsonify({
        "fund_perf": fund_perf,
        "monte_carlo": mc_perf
    })

@app.route("/api/screener", methods=["GET"])
def api_screener():
    sector = request.args.get("sector", "ALL")
    min_pe = float(request.args.get("min_pe", 0))
    max_pe = float(request.args.get("max_pe", 999))
    
    filtered = [s for s in SAMPLE_STOCKS if (sector == "ALL" or s["sector"] == sector) and (min_pe <= s["pe_ratio"] <= max_pe)]
    return jsonify({"stocks": filtered})

@app.route("/api/options/pricing", methods=["POST"])
def api_options_pricing():
    data = request.json or {}
    S = float(data.get("S", 100.0))
    K = float(data.get("K", 100.0))
    T = float(data.get("days", 30)) / 365.0
    r = float(data.get("r", 0.05))
    sigma = float(data.get("sigma", 0.25))
    q = float(data.get("q", 0.0))
    
    call_price = black_scholes_call(S, K, T, r, sigma, q)
    put_price = black_scholes_put(S, K, T, r, sigma, q)
    call_greeks = calculate_greeks(S, K, T, r, sigma, option_type="call", q=q)
    put_greeks = calculate_greeks(S, K, T, r, sigma, option_type="put", q=q)
    
    return jsonify({
        "call_price": round(call_price, 2),
        "put_price": round(put_price, 2),
        "call_greeks": call_greeks,
        "put_greeks": put_greeks
    })

@app.route("/api/options/payoff", methods=["POST"])
def api_options_payoff():
    data = request.json or {}
    strategy = data.get("strategy", "covered_call")
    S = float(data.get("S", 100.0))
    K = float(data.get("K", 100.0))
    days = int(data.get("days", 30))
    
    payoff_data = calculate_strategy_payoff(strategy, S, K, days)
    return jsonify(payoff_data)

@app.route("/api/backtest", methods=["POST"])
def api_backtest():
    data = request.json or {}
    strategy_type = data.get("strategy_type", "sma_cross")
    fast_win = int(data.get("fast_win", 10))
    slow_win = int(data.get("slow_win", 30))
    
    np.random.seed(42)
    daily_returns = np.random.normal(0.0008, 0.012, 252)
    prices = 100.0 * np.cumprod(1 + daily_returns)
    
    res = run_strategy_backtest(prices, strategy_type=strategy_type, fast_win=fast_win, slow_win=slow_win)
    risk_metrics = calculate_portfolio_risk_metrics(daily_returns)
    
    predictor = DirectionalPredictor()
    ml_sig = predictor.predict_next_signal(prices)
    
    return jsonify({
        "backtest": res,
        "risk_metrics": risk_metrics,
        "ml_signal": ml_sig,
        "prices": [round(p, 2) for p in prices]
    })

@app.route("/api/macro_signals", methods=["GET"])
def api_macro_signals():
    return jsonify(get_prediction_market_macro_signals())

@app.route("/api/education", methods=["GET"])
def api_education():
    return jsonify({"guides": get_educational_guides()})

@app.route("/api/tv_streams", methods=["GET"])
def api_tv_streams():
    return jsonify({
        "streams": [
            {"name": "CNBC Live Stream", "url": "https://www.newslive.com/american/cnbc.html"},
            {"name": "Bloomberg TV Live Stream", "url": "https://www.livestreamy.net/bloomberg/"}
        ]
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
