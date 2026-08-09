import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

class DirectionalPredictor:
    """
    AI/ML Directional Classifier (Learned in Class)
    Predicts next-period price movement (Up: 1, Down: 0) using Technical & Volatility Features.
    """
    def __init__(self, model_type="random_forest"):
        self.model_type = model_type
        if model_type == "random_forest":
            self.model = RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42)
        else:
            self.model = LogisticRegression()
            
        self.is_trained = False

    def extract_features(self, prices, volumes=None):
        """
        Engineers ML features:
        1. 5-day Return
        2. 10-day Return
        3. 20-day Volatility
        4. RSI (14)
        5. Distance from 20-day SMA
        """
        prices = np.array(prices, dtype=float)
        n = len(prices)
        if n < 30:
            return np.array([]), np.array([])
            
        returns_5d = (prices[20:] - prices[15:-5]) / prices[15:-5]
        returns_10d = (prices[20:] - prices[10:-10]) / prices[10:-10]
        
        vols_20d = np.array([np.std(np.diff(prices[i-20:i])/prices[i-20:i-1]) for i in range(20, n)])
        
        # Calculate distance to SMA20
        smas_20d = np.array([np.mean(prices[i-20:i]) for i in range(20, n)])
        dist_sma = (prices[20:] - smas_20d) / smas_20d
        
        X = np.column_stack([returns_5d, returns_10d, vols_20d, dist_sma])
        
        # Target: Next period return > 0
        future_returns = (prices[21:] - prices[20:-1]) / prices[20:-1]
        y = (future_returns > 0).astype(int)
        
        # Align X and y length
        X = X[:len(y)]
        return X, y

    def train(self, prices):
        X, y = self.extract_features(prices)
        if len(X) < 10:
            return {"success": False, "message": "Not enough data points for training"}
            
        self.model.fit(X, y)
        self.is_trained = True
        acc = self.model.score(X, y)
        
        return {
            "success": True,
            "training_accuracy": round(float(acc), 4),
            "samples": len(X)
        }

    def predict_next_signal(self, recent_prices):
        if not self.is_trained:
            # Auto train on historical if not trained
            self.train(recent_prices)
            
        X, _ = self.extract_features(recent_prices)
        if len(X) == 0:
            return {"signal": "HOLD", "probability_up": 0.50}
            
        latest_feature = X[-1].reshape(1, -1)
        prob_up = self.model.predict_proba(latest_feature)[0][1]
        
        if prob_up > 0.58:
            signal = "BULLISH BUY"
        elif prob_up < 0.42:
            signal = "BEARISH SELL"
        else:
            signal = "NEUTRAL HOLD"
            
        return {
            "signal": signal,
            "probability_up": round(float(prob_up), 4),
            "confidence": round(abs(prob_up - 0.5) * 200.0, 2)
        }
