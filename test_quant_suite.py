import unittest
import numpy as np
from quant_engine.options_math import black_scholes_call, black_scholes_put, calculate_greeks, implied_volatility, calculate_strategy_payoff
from quant_engine.portfolio import PortfolioTracker, simulate_sip_growth
from quant_engine.max_dama_algos import run_strategy_backtest, pairs_trading_zscore
from quant_engine.ml_strategies import DirectionalPredictor
from quant_engine.risk_engine import calculate_portfolio_risk_metrics, kelly_criterion, run_monte_carlo_simulation
from quant_engine.macro_signals import get_prediction_market_macro_signals, get_educational_guides

class TestQuantEngine(unittest.TestCase):
    def test_black_scholes_and_greeks(self):
        call = black_scholes_call(100, 100, 1.0, 0.05, 0.2)
        put = black_scholes_put(100, 100, 1.0, 0.05, 0.2)
        self.assertGreater(call, 0)
        self.assertGreater(put, 0)
        
        greeks = calculate_greeks(100, 100, 1.0, 0.05, 0.2, option_type="call")
        self.assertIn("delta", greeks)
        self.assertIn("gamma", greeks)
        self.assertIn("theta", greeks)
        self.assertIn("vega", greeks)
        
        iv = implied_volatility(call, 100, 100, 1.0, 0.05, option_type="call")
        self.assertAlmostEqual(iv, 0.2, delta=0.02)
        
    def test_portfolio_sip(self):
        tracker = PortfolioTracker(monthly_deposit=20000)
        res = tracker.add_monthly_sip("2026-08-09")
        self.assertEqual(res["deposited"], 20000)
        
        growth = simulate_sip_growth(20000, 36, 15.0)
        self.assertEqual(len(growth["months"]), 36)
        self.assertGreater(growth["final_wealth"], growth["final_invested"])
        
    def test_max_dama_backtest(self):
        prices = [100 + i + (i%3) for i in range(100)]
        res = run_strategy_backtest(prices, strategy_type="sma_cross", fast_win=5, slow_win=15)
        self.assertIn("sharpe_ratio", res)
        self.assertIn("equity_curve", res)
        
    def test_pairs_trading(self):
        p1 = [100 + i for i in range(50)]
        p2 = [200 + 2*i for i in range(50)]
        res = pairs_trading_zscore(p1, p2, window=10)
        self.assertIn("beta", res)
        self.assertIn("zscore", res)
        
    def test_ml_predictor(self):
        prices = [100 + i*0.5 + np.random.normal(0, 1) for i in range(60)]
        predictor = DirectionalPredictor()
        train_res = predictor.train(prices)
        self.assertTrue(train_res["success"])
        
        sig = predictor.predict_next_signal(prices)
        self.assertIn("signal", sig)
        
    def test_risk_engine(self):
        returns = np.random.normal(0.001, 0.01, 100)
        risk = calculate_portfolio_risk_metrics(returns)
        self.assertIn("sharpe_ratio", risk)
        
        kc = kelly_criterion(0.6, 1.5)
        self.assertGreater(kc, 0)
        
        mc = run_monte_carlo_simulation(initial_portfolio_val=20000, time_years=1)
        self.assertIn("p50_median", mc)

if __name__ == "__main__":
    unittest.main()
