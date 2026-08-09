import unittest
import numpy as np
from quant_engine.options_math import black_scholes_call, black_scholes_put, calculate_greeks, implied_volatility, calculate_strategy_payoff
from quant_engine.portfolio import HedgeFundPortfolioManager, simulate_quant_fund_performance
from quant_engine.max_dama_algos import run_strategy_backtest, pairs_trading_zscore
from quant_engine.ml_strategies import DirectionalPredictor
from quant_engine.risk_engine import calculate_portfolio_risk_metrics, run_hedge_fund_stress_tests, kelly_criterion, run_monte_carlo_simulation
from quant_engine.macro_signals import get_prediction_market_macro_signals, get_educational_guides

class TestHedgeFundQuantEngine(unittest.TestCase):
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
        
    def test_hedge_fund_portfolio(self):
        fund = HedgeFundPortfolioManager(initial_capital=20000, max_leverage=2.0)
        res = fund.execute_order("NVDA", 10, 120.0, order_type="LONG")
        self.assertTrue(res["success"])
        
        summary = fund.get_fund_summary({"NVDA": 125.0})
        self.assertIn("gross_exposure", summary)
        self.assertIn("net_exposure", summary)
        self.assertIn("leverage_factor", summary)
        
        sim = simulate_quant_fund_performance(20000, 36, 0.22, 0.12)
        self.assertEqual(len(sim["fund_aum"]), 37)
        self.assertGreater(sim["final_aum"], 20000)
        
    def test_stress_testing(self):
        st = run_hedge_fund_stress_tests(20000)
        self.assertEqual(len(st), 3)
        self.assertIn("2008 Lehman Liquidity Crisis", st[0]["name"])
        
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

if __name__ == "__main__":
    unittest.main()
