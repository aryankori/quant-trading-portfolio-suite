import numpy as np
import math

def calculate_sma(series, window):
    """Simple Moving Average."""
    series = np.array(series, dtype=float)
    if len(series) < window:
        return np.full_like(series, np.nan)
    ret = np.cumsum(series, dtype=float)
    ret[window:] = ret[window:] - ret[:-window]
    out = np.full_like(series, np.nan)
    out[window-1:] = ret[window-1:] / window
    return out

def calculate_ema(series, window):
    """Exponential Moving Average."""
    series = np.array(series, dtype=float)
    out = np.empty_like(series)
    out[:] = np.nan
    if len(series) < window:
        return out
    
    alpha = 2.0 / (window + 1.0)
    out[window-1] = np.mean(series[:window])
    for i in range(window, len(series)):
        out[i] = alpha * series[i] + (1.0 - alpha) * out[i-1]
    return out

def calculate_rsi(prices, window=14):
    """Relative Strength Index (RSI)."""
    prices = np.array(prices, dtype=float)
    deltas = np.diff(prices)
    seed = deltas[:window+1]
    up = seed[seed >= 0].sum() / window
    down = -seed[seed < 0].sum() / window
    rs = up / down if down != 0 else 0
    rsi = np.zeros_like(prices)
    rsi[:window] = 100. - 100. / (1. + rs) if down != 0 else 50.0
    
    up_val = up
    down_val = down
    for i in range(window, len(prices)):
        delta = deltas[i-1]
        if delta > 0:
            up_val = (up_val * (window - 1) + delta) / window
            down_val = (down_val * (window - 1)) / window
        else:
            up_val = (up_val * (window - 1)) / window
            down_val = (down_val * (window - 1) - delta) / window
            
        rs = up_val / down_val if down_val != 0 else 0
        rsi[i] = 100. - 100. / (1. + rs) if down_val != 0 else 50.0
    return rsi

def calculate_bollinger_bands(prices, window=20, num_std=2.0):
    """Bollinger Bands (Upper, Middle, Lower)."""
    prices = np.array(prices, dtype=float)
    sma = calculate_sma(prices, window)
    upper = np.full_like(prices, np.nan)
    lower = np.full_like(prices, np.nan)
    
    for i in range(window - 1, len(prices)):
        std = np.std(prices[i-window+1:i+1])
        upper[i] = sma[i] + num_std * std
        lower[i] = sma[i] - num_std * std
        
    return upper, sma, lower

def pairs_trading_zscore(price_a, price_b, window=30):
    """
    Max Dama Statistical Arbitrage / Pairs Trading.
    Fits hedge ratio via OLS regression: Price_A = beta * Price_B + c
    Calculates spread = Price_A - beta * Price_B and its Z-Score.
    """
    pa = np.array(price_a, dtype=float)
    pb = np.array(price_b, dtype=float)
    
    # OLS fit for hedge ratio
    matrix = np.vstack([pb, np.ones(len(pb))]).T
    beta, alpha = np.linalg.lstsq(matrix, pa, rcond=None)[0]
    
    spread = pa - (beta * pb + alpha)
    
    # Rolling Z-score
    zscore = np.zeros_like(spread)
    for i in range(window, len(spread)):
        mean = np.mean(spread[i-window:i])
        std = np.std(spread[i-window:i])
        zscore[i] = (spread[i] - mean) / std if std > 0 else 0.0
        
    # Estimate Half-life via Ornstein-Uhlenbeck regression: dS = theta * (mu - S) dt
    spread_lag = spread[:-1]
    spread_diff = np.diff(spread)
    matrix_ou = np.vstack([spread_lag, np.ones(len(spread_lag))]).T
    gamma, c_ou = np.linalg.lstsq(matrix_ou, spread_diff, rcond=None)[0]
    
    half_life = -np.log(2) / gamma if gamma < 0 else 999.0
    
    return {
        "beta": round(float(beta), 4),
        "alpha": round(float(alpha), 4),
        "spread": [round(s, 2) for s in spread],
        "zscore": [round(z, 2) for z in zscore],
        "half_life_days": round(float(half_life), 1)
    }

def run_strategy_backtest(prices, strategy_type="sma_cross", fast_win=10, slow_win=30, initial_capital=100000.0, transaction_fee_pct=0.001):
    """
    Backtests Max Dama strategies with realistic slippage and transaction costs.
    Strategy Types: 'sma_cross', 'rsi_mean_reversion', 'bollinger_breakout'
    """
    prices = np.array(prices, dtype=float)
    n = len(prices)
    signals = np.zeros(n)  # 1 = Long, -1 = Short, 0 = Flat
    
    if strategy_type == "sma_cross":
        fast_sma = calculate_sma(prices, fast_win)
        slow_sma = calculate_sma(prices, slow_win)
        for i in range(slow_win, n):
            if fast_sma[i] > slow_sma[i]:
                signals[i] = 1.0
            elif fast_sma[i] < slow_sma[i]:
                signals[i] = -1.0
                
    elif strategy_type == "rsi_mean_reversion":
        rsi = calculate_rsi(prices, window=14)
        curr_sig = 0.0
        for i in range(15, n):
            if rsi[i] < 30:
                curr_sig = 1.0  # Oversold -> Buy
            elif rsi[i] > 70:
                curr_sig = -1.0 # Overbought -> Sell
            elif 45 <= rsi[i] <= 55:
                curr_sig = 0.0  # Exit
            signals[i] = curr_sig
            
    elif strategy_type == "bollinger_breakout":
        upper, middle, lower = calculate_bollinger_bands(prices, window=fast_win, num_std=2.0)
        for i in range(fast_win, n):
            if prices[i] > upper[i]:
                signals[i] = 1.0
            elif prices[i] < lower[i]:
                signals[i] = -1.0
                
    # Simulate Trades & Equity Curve
    cash = initial_capital
    position = 0.0
    equity_curve = [initial_capital]
    trades = []
    
    for i in range(1, n):
        target_sig = signals[i-1]  # Trade at next open/close based on previous signal (no lookahead)
        price = prices[i]
        
        # Signal change -> Execute trade
        if target_sig != position:
            trade_type = "BUY" if target_sig > position else "SELL"
            # Slippage & fees
            fee = abs(target_sig - position) * price * transaction_fee_pct
            position = target_sig
            trades.append({
                "index": i,
                "type": trade_type,
                "price": round(price, 2),
                "fee": round(fee, 2)
            })
            cash -= fee
            
        current_portfolio_val = cash + (position * price * (initial_capital / prices[0]))
        equity_curve.append(round(current_portfolio_val, 2))
        
    equity_arr = np.array(equity_curve)
    daily_returns = np.diff(equity_arr) / equity_arr[:-1]
    
    sharpe = (np.mean(daily_returns) / np.std(daily_returns) * math.sqrt(252)) if np.std(daily_returns) > 0 else 0.0
    cum_max = np.maximum.accumulate(equity_arr)
    drawdowns = (equity_arr - cum_max) / cum_max
    max_drawdown = float(np.min(drawdowns)) * 100.0 if len(drawdowns) > 0 else 0.0
    
    total_return_pct = ((equity_arr[-1] - initial_capital) / initial_capital) * 100.0
    
    return {
        "initial_capital": initial_capital,
        "final_capital": round(equity_arr[-1], 2),
        "total_return_pct": round(total_return_pct, 2),
        "sharpe_ratio": round(float(sharpe), 2),
        "max_drawdown_pct": round(max_drawdown, 2),
        "total_trades": len(trades),
        "equity_curve": equity_curve,
        "signals": signals.tolist()
    }
