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
from quant_engine.portfolio import PortfolioTracker, simulate_sip_growth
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
    kelly_criterion,
    run_monte_carlo_simulation
)
from quant_engine.macro_signals import get_prediction_market_macro_signals, get_educational_guides

app = Flask(__name__)

# Global Portfolio Instance initialized with 20k deposit
portfolio_tracker = PortfolioTracker(monthly_deposit=20000.0)

# Mock Sample Stock Database for Screener (FinScreener style)
SAMPLE_STOCKS = [
    {"symbol": "RELIANCE", "name": "Reliance Industries", "sector": "Energy", "price": 2980.50, "pe_ratio": 26.4, "beta": 0.95, "rsi": 56.2, "iv_rank": 42.0, "market_cap_b": 240.5},
    {"symbol": "TCS", "name": "Tata Consultancy Services", "sector": "Technology", "price": 4210.00, "pe_ratio": 31.2, "beta": 0.72, "rsi": 62.4, "iv_rank": 35.5, "market_cap_b": 185.2},
    {"symbol": "HDFCBANK", "name": "HDFC Bank Ltd", "sector": "Banking", "price": 1640.25, "pe_ratio": 18.5, "beta": 1.10, "rsi": 44.8, "iv_rank": 68.0, "market_cap_b": 150.8},
    {"symbol": "INFY", "name": "Infosys Ltd", "sector": "Technology", "price": 1785.60, "pe_ratio": 28.1, "beta": 0.85, "rsi": 58.9, "iv_rank": 38.2, "market_cap_b": 92.4},
    {"symbol": "ICICIBANK", "name": "ICICI Bank Ltd", "sector": "Banking", "price": 1180.75, "pe_ratio": 17.2, "beta": 1.15, "rsi": 52.1, "iv_rank": 49.0, "market_cap_b": 110.1},
    {"symbol": "NVDA", "name": "NVIDIA Corp (US)", "sector": "Semiconductors", "price": 128.50, "pe_ratio": 64.5, "beta": 1.75, "rsi": 68.1, "iv_rank": 78.4, "market_cap_b": 3150.0},
    {"symbol": "AAPL", "name": "Apple Inc (US)", "sector": "Technology", "price": 224.30, "pe_ratio": 33.8, "beta": 1.02, "rsi": 51.5, "iv_rank": 29.8, "market_cap_b": 3420.0},
    {"symbol": "MSFT", "name": "Microsoft Corp (US)", "sector": "Technology", "price": 448.90, "pe_ratio": 35.1, "beta": 0.89, "rsi": 55.4, "iv_rank": 33.1, "market_cap_b": 3330.0}
]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/screener", methods=["GET"])
def api_screener():
    """FinScreener Endpoint with filtering."""
    sector = request.args.get("sector", "ALL")
    min_pe = float(request.args.get("min_pe", 0))
    max_pe = float(request.args.get("max_pe", 999))
    
    filtered = []
    for s in SAMPLE_STOCKS:
        if (sector == "ALL" or s["sector"] == sector) and (min_pe <= s["pe_ratio"] <= max_pe):
            filtered.append(s)
    return jsonify({"stocks": filtered})

@app.route("/api/options/pricing", methods=["POST"])
def api_options_pricing():
    """Black-Scholes & Greeks Calculation."""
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

@app.route("/api/portfolio/sip_simulation", methods=["POST"])
def api_sip_simulation():
    data = request.json or {}
    monthly_sip = float(data.get("monthly_sip", 20000))
    months = int(data.get("months", 36))
    annual_return = float(data.get("annual_return", 15.0))
    
    sip_result = simulate_sip_growth(monthly_sip, months, annual_return)
    mc_result = run_monte_carlo_simulation(
        initial_portfolio_val=monthly_sip * months * 0.5,
        expected_annual_return=annual_return / 100.0,
        annual_volatility=0.18,
        time_years=months / 12.0
    )
    
    return jsonify({
        "sip": sip_result,
        "monte_carlo": mc_result
    })

@app.route("/api/backtest", methods=["POST"])
def api_backtest():
    data = request.json or {}
    strategy_type = data.get("strategy_type", "sma_cross")
    fast_win = int(data.get("fast_win", 10))
    slow_win = int(data.get("slow_win", 30))
    
    # Generate synthetic price series for demonstration
    np.random.seed(42)
    daily_returns = np.random.normal(0.0005, 0.015, 252)
    prices = 100.0 * np.cumprod(1 + daily_returns)
    
    res = run_strategy_backtest(prices, strategy_type=strategy_type, fast_win=fast_win, slow_win=slow_win)
    risk_metrics = calculate_portfolio_risk_metrics(daily_returns)
    
    # ML Prediction signal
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
            {
                "name": "CNBC Live Stream",
                "url": "https://www.newslive.com/american/cnbc.html",
                "network": "CNBC",
                "description": "Live US & Global Markets, Closing Bell, Squawk Box."
            },
            {
                "name": "Bloomberg TV Live Stream",
                "url": "https://www.livestreamy.net/bloomberg/",
                "network": "Bloomberg",
                "description": "Global Quant & Macro news, Bloomberg Surveillance, Markets Live."
            }
        ]
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
