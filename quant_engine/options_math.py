import math
from scipy.stats import norm
import numpy as np

def d1(S, K, T, r, sigma, q=0.0):
    """Calculate d1 parameter for Black-Scholes formula."""
    if T <= 0 or sigma <= 0 or S <= 0 or K <= 0:
        return 0.0
    return (math.log(S / K) + (r - q + 0.5 * sigma ** 2) * T) / (sigma * math.sqrt(T))

def d2(S, K, T, r, sigma, q=0.0):
    """Calculate d2 parameter for Black-Scholes formula."""
    if T <= 0 or sigma <= 0:
        return 0.0
    return d1(S, K, T, r, sigma, q) - sigma * math.sqrt(T)

def black_scholes_call(S, K, T, r, sigma, q=0.0):
    """Black-Scholes European Call Price."""
    if T <= 0:
        return max(0.0, S - K)
    _d1 = d1(S, K, T, r, sigma, q)
    _d2 = d2(S, K, T, r, sigma, q)
    return S * math.exp(-q * T) * norm.cdf(_d1) - K * math.exp(-r * T) * norm.cdf(_d2)

def black_scholes_put(S, K, T, r, sigma, q=0.0):
    """Black-Scholes European Put Price."""
    if T <= 0:
        return max(0.0, K - S)
    _d1 = d1(S, K, T, r, sigma, q)
    _d2 = d2(S, K, T, r, sigma, q)
    return K * math.exp(-r * T) * norm.cdf(-_d2) - S * math.exp(-q * T) * norm.cdf(-_d1)

def calculate_greeks(S, K, T, r, sigma, option_type="call", q=0.0):
    """
    Calculate Option Greeks: Delta, Gamma, Theta, Vega, Rho.
    """
    if T <= 0 or sigma <= 0 or S <= 0 or K <= 0:
        return {
            "delta": 1.0 if option_type == "call" and S > K else (0.0 if option_type == "call" else (-1.0 if S < K else 0.0)),
            "gamma": 0.0,
            "theta": 0.0,
            "vega": 0.0,
            "rho": 0.0
        }
    
    _d1 = d1(S, K, T, r, sigma, q)
    _d2 = d2(S, K, T, r, sigma, q)
    pdf_d1 = norm.pdf(_d1)
    sqrt_T = math.sqrt(T)
    
    # Common Gamma and Vega
    gamma = (math.exp(-q * T) * pdf_d1) / (S * sigma * sqrt_T)
    vega = S * math.exp(-q * T) * pdf_d1 * sqrt_T / 100.0  # Normalized to 1% change
    
    if option_type.lower() == "call":
        delta = math.exp(-q * T) * norm.cdf(_d1)
        theta_annual = (-(S * sigma * math.exp(-q * T) * pdf_d1) / (2 * sqrt_T) 
                        - r * K * math.exp(-r * T) * norm.cdf(_d2)
                        + q * S * math.exp(-q * T) * norm.cdf(_d1))
        rho = K * T * math.exp(-r * T) * norm.cdf(_d2) / 100.0
    else:
        delta = -math.exp(-q * T) * norm.cdf(-_d1)
        theta_annual = (-(S * sigma * math.exp(-q * T) * pdf_d1) / (2 * sqrt_T) 
                        + r * K * math.exp(-r * T) * norm.cdf(-_d2)
                        - q * S * math.exp(-q * T) * norm.cdf(-_d1))
        rho = -K * T * math.exp(-r * T) * norm.cdf(-_d2) / 100.0
        
    theta_daily = theta_annual / 365.0
    
    return {
        "delta": round(delta, 4),
        "gamma": round(gamma, 6),
        "theta": round(theta_daily, 4),
        "vega": round(vega, 4),
        "rho": round(rho, 4)
    }

def implied_volatility(market_price, S, K, T, r, option_type="call", q=0.0, max_iter=100, tol=1e-5):
    """
    Solves for Implied Volatility using Newton-Raphson with Brent fallback.
    """
    if market_price <= 0 or T <= 0 or S <= 0 or K <= 0:
        return 0.0
    
    # Intrinsic check
    intrinsic = max(0.0, S - K) if option_type == "call" else max(0.0, K - S)
    if market_price < intrinsic:
        return 0.0
    
    sigma = 0.3  # Initial guess
    for _ in range(max_iter):
        price = black_scholes_call(S, K, T, r, sigma, q) if option_type == "call" else black_scholes_put(S, K, T, r, sigma, q)
        diff = price - market_price
        if abs(diff) < tol:
            return round(sigma, 4)
        
        # Vega (un-normalized)
        _d1 = d1(S, K, T, r, sigma, q)
        v = S * math.exp(-q * T) * norm.pdf(_d1) * math.sqrt(T)
        if abs(v) < 1e-8:
            break
        sigma -= diff / v
        if sigma <= 0 or sigma > 5.0:
            sigma = 0.3
            break
            
    # Fallback to grid search if Newton fails
    best_sigma = 0.2
    min_diff = float("inf")
    for test_sig in np.linspace(0.01, 3.0, 300):
        p = black_scholes_call(S, K, T, r, test_sig, q) if option_type == "call" else black_scholes_put(S, K, T, r, test_sig, q)
        d = abs(p - market_price)
        if d < min_diff:
            min_diff = d
            best_sigma = test_sig
            
    return round(float(best_sigma), 4)

def calculate_strategy_payoff(strategy_name, S_current, K_center, expiry_days, r=0.05, sigma=0.25):
    """
    Generates dynamic payoff curves for popular multi-leg options strategies.
    Strategies: 'covered_call', 'bull_call_spread', 'bear_put_spread', 'straddle', 'iron_condor'
    """
    S_range = np.linspace(S_current * 0.7, S_current * 1.3, 100)
    T = max(1, expiry_days) / 365.0
    payoff_at_expiry = []
    payoff_current = []
    
    if strategy_name == "covered_call":
        # Buy Stock at S_current, Sell Call at K = S_current * 1.05
        K_call = K_center * 1.05
        premium = black_scholes_call(S_current, K_call, T, r, sigma)
        for s in S_range:
            payoff_exp = (s - S_current) + premium - max(0, s - K_call)
            curr_val = (s - S_current) + premium - black_scholes_call(s, K_call, T, r, sigma)
            payoff_at_expiry.append(round(payoff_exp, 2))
            payoff_current.append(round(curr_val, 2))
            
    elif strategy_name == "bull_call_spread":
        # Buy Call K1 (S_current), Sell Call K2 (S_current * 1.05)
        K1 = K_center
        K2 = K_center * 1.05
        cost = black_scholes_call(S_current, K1, T, r, sigma) - black_scholes_call(S_current, K2, T, r, sigma)
        for s in S_range:
            payoff_exp = max(0, s - K1) - max(0, s - K2) - cost
            curr_val = black_scholes_call(s, K1, T, r, sigma) - black_scholes_call(s, K2, T, r, sigma) - cost
            payoff_at_expiry.append(round(payoff_exp, 2))
            payoff_current.append(round(curr_val, 2))
            
    elif strategy_name == "bear_put_spread":
        # Buy Put K2 (S_current), Sell Put K1 (S_current * 0.95)
        K1 = K_center * 0.95
        K2 = K_center
        cost = black_scholes_put(S_current, K2, T, r, sigma) - black_scholes_put(S_current, K1, T, r, sigma)
        for s in S_range:
            payoff_exp = max(0, K2 - s) - max(0, K1 - s) - cost
            curr_val = black_scholes_put(s, K2, T, r, sigma) - black_scholes_put(s, K1, T, r, sigma) - cost
            payoff_at_expiry.append(round(payoff_exp, 2))
            payoff_current.append(round(curr_val, 2))
            
    elif strategy_name == "straddle":
        # Buy Call & Put at K_center
        cost = black_scholes_call(S_current, K_center, T, r, sigma) + black_scholes_put(S_current, K_center, T, r, sigma)
        for s in S_range:
            payoff_exp = max(0, s - K_center) + max(0, K_center - s) - cost
            curr_val = black_scholes_call(s, K_center, T, r, sigma) + black_scholes_put(s, K_center, T, r, sigma) - cost
            payoff_at_expiry.append(round(payoff_exp, 2))
            payoff_current.append(round(curr_val, 2))
            
    elif strategy_name == "iron_condor":
        # Sell Put K2 (0.97), Buy Put K1 (0.93), Sell Call K3 (1.03), Buy Call K4 (1.07)
        K1, K2, K3, K4 = K_center * 0.93, K_center * 0.97, K_center * 1.03, K_center * 1.07
        credit = (black_scholes_put(S_current, K2, T, r, sigma) - black_scholes_put(S_current, K1, T, r, sigma) +
                  black_scholes_call(S_current, K3, T, r, sigma) - black_scholes_call(S_current, K4, T, r, sigma))
        for s in S_range:
            payoff_exp = credit - max(0, K2 - s) + max(0, K1 - s) - max(0, s - K3) + max(0, s - K4)
            curr_val = credit - (black_scholes_put(s, K2, T, r, sigma) - black_scholes_put(s, K1, T, r, sigma) +
                                 black_scholes_call(s, K3, T, r, sigma) - black_scholes_call(s, K4, T, r, sigma))
            payoff_at_expiry.append(round(payoff_exp, 2))
            payoff_current.append(round(curr_val, 2))
    else:
        # Default single call
        cost = black_scholes_call(S_current, K_center, T, r, sigma)
        for s in S_range:
            payoff_at_expiry.append(round(max(0, s - K_center) - cost, 2))
            payoff_current.append(round(black_scholes_call(s, K_center, T, r, sigma) - cost, 2))
            
    return {
        "stock_prices": [round(s, 2) for s in S_range],
        "payoff_at_expiry": payoff_at_expiry,
        "payoff_current": payoff_current
    }
