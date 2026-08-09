import numpy as np

def get_prediction_market_macro_signals():
    """
    Parses & simulates prediction market probability sentiment (Polymarket & Kalshi)
    and global macro indicators (RBI/Fed Interest Rates, Inflation, Tech Sentiment).
    """
    prediction_markets = [
        {
            "id": "poly_fed_rate_cut",
            "source": "Polymarket",
            "event": "Fed Interest Rate Cut in Q3/Q4",
            "probability_pct": 74.5,
            "change_24h_pct": +3.2,
            "market_impact": "BULLISH_EQUITIES",
            "implied_sentiment": "High probability of monetary easing -> Positive for Growth & Tech Stocks."
        },
        {
            "id": "kalshi_rbi_repo_rate",
            "source": "Kalshi",
            "event": "RBI Repo Rate Hold at 6.50%",
            "probability_pct": 88.0,
            "change_24h_pct": -0.5,
            "market_impact": "NEUTRAL_STABLE",
            "implied_sentiment": "Stable interest rate environment -> Favorable for Indian Banking & Nifty."
        },
        {
            "id": "poly_us_recession_2026",
            "source": "Polymarket",
            "event": "US Recession Declared in 2026",
            "probability_pct": 18.2,
            "change_24h_pct": -2.1,
            "market_impact": "LOW_TAIL_RISK",
            "implied_sentiment": "Low probability of soft landing disruption."
        },
        {
            "id": "kalshi_ai_capex_boom",
            "source": "Kalshi",
            "event": "Global Big Tech AI CapEx Exceeds $200B",
            "probability_pct": 91.5,
            "change_24h_pct": +1.8,
            "market_impact": "VERY_BULLISH_TECH",
            "implied_sentiment": "Strong tailwinds for Semiconductor, Hardware & AI Infrastructure stocks."
        }
    ]
    
    # Calculate aggregate macro score (-100 Bearish to +100 Bullish)
    aggregate_score = 42.5
    
    return {
        "prediction_markets": prediction_markets,
        "aggregate_macro_score": aggregate_score,
        "macro_regime": "EXPANSIONARY_BULLISH",
        "last_updated": "2026-08-09"
    }

def get_educational_guides():
    """
    Curated Quant Finance & Options Education Hub referencing Investopedia & Khan Academy.
    """
    return [
        {
            "title": "Black-Scholes Option Pricing Model",
            "category": "Options Mathematics",
            "investopedia_url": "https://www.investopedia.com/terms/b/blackscholes.asp",
            "khan_academy_url": "https://www.khanacademy.org/economics-finance-domain/core-finance/derivative-securities",
            "summary": "Formula for pricing European options using underlying price, strike, time to expiration, risk-free rate, and volatility.",
            "formula": "C = S_0 N(d_1) - K e^{-rT} N(d_2)",
            "key_takeaway": "Implied Volatility (IV) is the only unobservable input and represents the market's forecast of future price movement."
        },
        {
            "title": "Option Greeks: Delta, Gamma, Theta, Vega",
            "category": "Options Risk",
            "investopedia_url": "https://www.investopedia.com/trading/using-the-greeks-to-understand-options/",
            "khan_academy_url": "https://www.khanacademy.org/economics-finance-domain/core-finance",
            "summary": "Measure sensitivity of option price to underlying price changes (Delta), Delta rate of change (Gamma), time decay (Theta), and volatility (Vega).",
            "formula": "\\Delta = \\frac{\\partial C}{\\partial S}, \\quad \\Gamma = \\frac{\\partial^2 C}{\\partial S^2}, \\quad \\Theta = \\frac{\\partial C}{\\partial t}",
            "key_takeaway": "Theta works against option buyers every single day as expiration approaches."
        },
        {
            "title": "Statistical Arbitrage & Pairs Trading",
            "category": "Quantitative Strategies",
            "investopedia_url": "https://www.investopedia.com/terms/p/pairstrading.asp",
            "khan_academy_url": "https://www.khanacademy.org/economics-finance-domain",
            "summary": "Trading strategy based on mean reversion of co-integrated stock spreads (e.g. TCS vs INFOSYS).",
            "formula": "\\text{Spread} = P_A - \\beta P_B",
            "key_takeaway": "When the spread Z-score deviates beyond +/- 2 standard deviations, sell the outperforming stock and buy the underperforming one."
        },
        {
            "title": "Value at Risk (VaR) & Expected Shortfall (CVaR)",
            "category": "Risk Management",
            "investopedia_url": "https://www.investopedia.com/terms/v/var.asp",
            "khan_academy_url": "https://www.khanacademy.org/economics-finance-domain/core-finance/investment-vehicles-tutorial",
            "summary": "Quantifies maximum expected loss over a specific time horizon at a given confidence level (e.g., 95%).",
            "formula": "\\text{VaR}_{\\alpha} = -\\text{Percentile}(R, 1-\\alpha)",
            "key_takeaway": "CVaR (Expected Shortfall) measures the average loss in the worst tail cases where VaR is exceeded."
        },
        {
            "title": "The Kelly Criterion",
            "category": "Position Sizing",
            "investopedia_url": "https://www.investopedia.com/articles/trading/04/091504.asp",
            "khan_academy_url": "https://www.khanacademy.org/economics-finance-domain",
            "summary": "Formula used to determine optimal fraction of bankroll/capital to allocate to a trade given win probability and payoff ratio.",
            "formula": "f^* = \\frac{p \\cdot b - q}{b}",
            "key_takeaway": "Fractional Kelly (e.g., Half-Kelly) is widely used in quant hedge funds to avoid catastrophic drawdowns."
        }
    ]
