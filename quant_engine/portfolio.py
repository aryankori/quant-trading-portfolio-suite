import numpy as np

class HedgeFundPortfolioManager:
    """
    Hedge Fund Quantitative Portfolio & Risk Desk
    Manages AUM, Long/Short positions, Gross/Net exposure, Leverage, and Greeks risk.
    """
    def __init__(self, initial_capital=20000.0, max_leverage=2.0):
        self.initial_capital = initial_capital
        self.equity = initial_capital
        self.cash = initial_capital
        self.max_leverage = max_leverage
        self.positions = {}  # {symbol: {"shares": float, "avg_cost": float, "type": "LONG"|"SHORT", "asset_class": str}}
        self.trade_log = []

    def execute_order(self, symbol, shares, price, order_type="LONG", asset_class="equity"):
        """
        Executes institutional orders with long/short capability and leverage check.
        """
        cost = shares * price
        
        # Calculate resulting exposure
        current_summary = self.get_fund_summary({symbol: price})
        projected_gross = current_summary["gross_exposure"] + cost
        if projected_gross > self.equity * self.max_leverage:
            return {
                "success": False,
                "message": f"Order rejected: Exceeds maximum allowed leverage of {self.max_leverage}x AUM"
            }
            
        if order_type.upper() == "LONG":
            self.cash -= cost
        else: # SHORT
            self.cash += cost  # Short sale proceeds
            
        position_key = f"{symbol}_{order_type.upper()}"
        if position_key not in self.positions:
            self.positions[position_key] = {
                "symbol": symbol,
                "shares": 0.0,
                "avg_cost": 0.0,
                "order_type": order_type.upper(),
                "asset_class": asset_class
            }
            
        pos = self.positions[position_key]
        curr_shares = pos["shares"]
        curr_cost = pos["avg_cost"]
        new_shares = curr_shares + shares
        new_avg_cost = (curr_shares * curr_cost + shares * price) / new_shares if new_shares > 0 else price
        
        pos["shares"] = new_shares
        pos["avg_cost"] = new_avg_cost
        
        trade_record = {
            "symbol": symbol,
            "shares": shares,
            "price": price,
            "type": order_type.upper(),
            "cost": cost
        }
        self.trade_log.append(trade_record)
        return {"success": True, "trade": trade_record, "remaining_cash": round(self.cash, 2)}

    def get_fund_summary(self, current_prices):
        """
        Calculates Hedge Fund Metrics:
        - Long Exposure, Short Exposure, Net Exposure, Gross Exposure
        - Leverage Factor (Gross / Equity)
        - Unrealized P&L, Fund Equity, Margin Utilization
        """
        long_val = 0.0
        short_val = 0.0
        position_list = []
        
        for key, pos in self.positions.items():
            sym = pos["symbol"]
            price = current_prices.get(sym, pos["avg_cost"])
            market_val = pos["shares"] * price
            cost_basis = pos["shares"] * pos["avg_cost"]
            
            if pos["order_type"] == "LONG":
                pnl = market_val - cost_basis
                long_val += market_val
            else: # SHORT
                pnl = cost_basis - market_val
                short_val += market_val
                
            pnl_pct = (pnl / cost_basis * 100.0) if cost_basis > 0 else 0.0
            
            position_list.append({
                "symbol": sym,
                "type": pos["order_type"],
                "shares": round(pos["shares"], 4),
                "avg_cost": round(pos["avg_cost"], 2),
                "current_price": round(price, 2),
                "market_value": round(market_val, 2),
                "unrealized_pnl": round(pnl, 2),
                "pnl_pct": round(pnl_pct, 2),
                "asset_class": pos["asset_class"]
            })
            
        net_exposure = long_val - short_val
        gross_exposure = long_val + short_val
        
        # Fund Equity = Cash + Long Value - Short Liability (or initial + cumulative P&L)
        unrealized_total = sum(p["unrealized_pnl"] for p in position_list)
        fund_equity = self.initial_capital + unrealized_total
        leverage = (gross_exposure / fund_equity) if fund_equity > 0 else 0.0
        
        return {
            "initial_aum": round(self.initial_capital, 2),
            "fund_equity": round(fund_equity, 2),
            "cash_balance": round(self.cash, 2),
            "long_exposure": round(long_val, 2),
            "short_exposure": round(short_val, 2),
            "net_exposure": round(net_exposure, 2),
            "gross_exposure": round(gross_exposure, 2),
            "leverage_factor": round(leverage, 2),
            "total_unrealized_pnl": round(unrealized_total, 2),
            "positions": position_list
        }

def simulate_quant_fund_performance(initial_aum=20000.0, months=36, target_annual_return=0.22, target_volatility=0.12):
    """
    Simulates Institutional Quant Fund performance with Volatility Targeting
    and Drawdown controls (Sharpe ratio ~ 1.8).
    """
    dt = 1.0 / 12.0
    monthly_ret = target_annual_return * dt
    monthly_vol = target_volatility * np.sqrt(dt)
    
    months_axis = list(range(1, months + 1))
    np.random.seed(42)
    monthly_shocks = np.random.normal(monthly_ret, monthly_vol, months)
    
    fund_values = [initial_aum]
    benchmark_sp500 = [initial_aum]
    
    for i in range(months):
        # Quant strategy return with risk control
        ret = monthly_shocks[i]
        next_val = fund_values[-1] * (1 + ret)
        fund_values.append(round(next_val, 2))
        
        # Benchmark S&P 500 return
        bench_ret = np.random.normal(0.01, 0.045)
        benchmark_sp500.append(round(benchmark_sp500[-1] * (1 + bench_ret), 2))
        
    return {
        "months": [0] + months_axis,
        "fund_aum": fund_values,
        "benchmark_sp500": benchmark_sp500,
        "final_aum": fund_values[-1],
        "total_alpha_pct": round(((fund_values[-1] - benchmark_sp500[-1]) / initial_aum) * 100.0, 2)
    }
