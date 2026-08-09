import numpy as np

class PortfolioTracker:
    def __init__(self, monthly_deposit=20000.0, initial_cash=0.0):
        self.monthly_deposit = monthly_deposit
        self.cash = initial_cash
        self.positions = {}  # {symbol: {"shares": float, "avg_cost": float, "asset_type": str}}
        self.history = []     # List of monthly snapshots
        self.total_deposited = 0.0

    def add_monthly_sip(self, date_str):
        """Simulates the monthly SIP inflow of 20,000 INR/USD."""
        self.cash += self.monthly_deposit
        self.total_deposited += self.monthly_deposit
        return {
            "date": date_str,
            "deposited": self.monthly_deposit,
            "total_deposited": self.total_deposited,
            "cash_balance": self.cash
        }

    def buy_asset(self, symbol, shares, price, asset_type="equity"):
        cost = shares * price
        if cost > self.cash:
            return {"success": False, "message": "Insufficient cash balance"}
        
        self.cash -= cost
        if symbol not in self.positions:
            self.positions[symbol] = {"shares": 0.0, "avg_cost": 0.0, "asset_type": asset_type}
        
        curr_shares = self.positions[symbol]["shares"]
        curr_cost = self.positions[symbol]["avg_cost"]
        new_shares = curr_shares + shares
        new_avg_cost = (curr_shares * curr_cost + shares * price) / new_shares if new_shares > 0 else price
        
        self.positions[symbol]["shares"] = new_shares
        self.positions[symbol]["avg_cost"] = new_avg_cost
        
        return {
            "success": True,
            "symbol": symbol,
            "bought_shares": shares,
            "price": price,
            "cash_remaining": self.cash
        }

    def sell_asset(self, symbol, shares, price):
        if symbol not in self.positions or self.positions[symbol]["shares"] < shares:
            return {"success": False, "message": "Insufficient position to sell"}
        
        revenue = shares * price
        self.cash += revenue
        self.positions[symbol]["shares"] -= shares
        
        if self.positions[symbol]["shares"] <= 0:
            del self.positions[symbol]
            
        return {
            "success": True,
            "symbol": symbol,
            "sold_shares": shares,
            "price": price,
            "cash_remaining": self.cash
        }

    def get_portfolio_summary(self, current_prices):
        """
        Calculates current portfolio value, P&L, sector weights, and asset breakdown.
        """
        total_equity_value = 0.0
        position_details = []
        
        for symbol, info in self.positions.items():
            price = current_prices.get(symbol, info["avg_cost"])
            market_val = info["shares"] * price
            cost_basis = info["shares"] * info["avg_cost"]
            pnl = market_val - cost_basis
            pnl_pct = (pnl / cost_basis * 100.0) if cost_basis > 0 else 0.0
            
            total_equity_value += market_val
            position_details.append({
                "symbol": symbol,
                "shares": round(info["shares"], 4),
                "avg_cost": round(info["avg_cost"], 2),
                "current_price": round(price, 2),
                "market_value": round(market_val, 2),
                "unrealized_pnl": round(pnl, 2),
                "pnl_pct": round(pnl_pct, 2),
                "asset_type": info.get("asset_type", "equity")
            })
            
        total_portfolio_val = total_equity_value + self.cash
        overall_pnl = total_portfolio_val - self.total_deposited
        overall_pnl_pct = (overall_pnl / self.total_deposited * 100.0) if self.total_deposited > 0 else 0.0
        
        return {
            "total_deposited": round(self.total_deposited, 2),
            "cash_balance": round(self.cash, 2),
            "equity_value": round(total_equity_value, 2),
            "total_portfolio_value": round(total_portfolio_val, 2),
            "total_pnl": round(overall_pnl, 2),
            "total_pnl_pct": round(overall_pnl_pct, 2),
            "positions": position_details
        }

def simulate_sip_growth(monthly_sip=20000, months=36, annual_return_pct=15.0):
    """
    Simulates monthly SIP growth compounding over time.
    Returns monthly timelines for visualization.
    """
    monthly_rate = (1 + annual_return_pct / 100.0) ** (1/12) - 1
    months_axis = list(range(1, months + 1))
    invested_timeline = []
    wealth_timeline = []
    
    total_invested = 0.0
    current_wealth = 0.0
    
    for m in months_axis:
        total_invested += monthly_sip
        current_wealth = (current_wealth + monthly_sip) * (1 + monthly_rate)
        invested_timeline.append(round(total_invested, 2))
        wealth_timeline.append(round(current_wealth, 2))
        
    return {
        "months": months_axis,
        "invested": invested_timeline,
        "wealth": wealth_timeline,
        "final_invested": round(total_invested, 2),
        "final_wealth": round(current_wealth, 2),
        "estimated_returns": round(current_wealth - total_invested, 2)
    }
