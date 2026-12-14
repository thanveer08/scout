"""
ML Service — Market Value Estimation using supervised learning.

Trains a model to estimate a player's market value from performance features.
The gap between predicted and actual value can flag "undervalued" players.

Models used:
  - Baseline: position-group median value (sanity check).
  - Model 1: RandomForestRegressor (robust, interpretable feature importances).
  - Model 2: (Optional) XGBoost for comparison.

WHY RandomForest first?
  - Works well on tabular data with mixed feature types.
  - Built-in feature importance for explainability.
  - Less prone to overfitting than a single decision tree.
  - No extensive hyperparameter tuning needed to get reasonable results.

WHY NOT a neural network?
  - Dataset is small (~2000 players), tabular, and low-dimensional.
  - Neural nets need much more data and tuning for marginal gains here.
  - RandomForest is more interpretable — important for a scouting tool.
"""

from __future__ import annotations
import os
import json
import numpy as np
import joblib
from typing import Optional
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# Path for saving trained models
MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "ml_models")


class MarketValueModel:
    """
    Predicts player market value from performance and profile features.
    """

    FEATURES = [
        "age", "minutes_played", "goals", "assists",
        "goals_per_90", "assists_per_90",
        "xg_per_90", "xa_per_90",
        "passes_completed_pct", "key_passes_per_90",
        "progressive_passes_per_90", "progressive_carries_per_90",
        "tackles_per_90", "interceptions_per_90",
        "aerial_duels_won_pct", "dribbles_completed",
    ]

    CATEGORICAL_FEATURES = ["position_group", "league"]

    def __init__(self):
        self.model: Optional[RandomForestRegressor] = None
        self.scaler: Optional[StandardScaler] = None
        self.label_encoders: dict[str, LabelEncoder] = {}
        self.feature_names: list[str] = []
        self.metrics: dict = {}
        self.is_trained: bool = False

    def prepare_features(self, players: list[dict]) -> tuple[np.ndarray, list[str]]:
        """
        Convert player dicts to a feature matrix.
        Handles missing values and encodes categoricals.
        """
        feature_names = list(self.FEATURES)
        rows = []

        for p in players:
            row = []
            for feat in self.FEATURES:
                val = p.get(feat)
                if val is None or (isinstance(val, float) and np.isnan(val)):
                    row.append(0.0)  # Impute missing with 0
                else:
                    row.append(float(val))
            rows.append(row)

        X = np.array(rows, dtype=np.float64)

        # Encode categorical features
        for cat_feat in self.CATEGORICAL_FEATURES:
            cat_values = []
            for p in players:
                val = p.get(cat_feat, "unknown")
                cat_values.append(str(val) if val else "unknown")

            if cat_feat not in self.label_encoders:
                le = LabelEncoder()
                encoded = le.fit_transform(cat_values)
                self.label_encoders[cat_feat] = le
            else:
                le = self.label_encoders[cat_feat]
                # Handle unseen labels
                encoded = []
                for v in cat_values:
                    if v in le.classes_:
                        encoded.append(le.transform([v])[0])
                    else:
                        encoded.append(-1)  # Unknown category
                encoded = np.array(encoded)

            X = np.column_stack([X, encoded])
            feature_names.append(cat_feat)

        self.feature_names = feature_names
        return X, feature_names

    def train(self, players: list[dict]) -> dict:
        """
        Train the market value prediction model.

        Args:
            players: List of player dicts with features and 'market_value_eur'.

        Returns:
            Dictionary of evaluation metrics.
        """
        # Filter players with valid market values
        valid_players = [
            p for p in players
            if p.get("market_value_eur") is not None and p["market_value_eur"] > 0
        ]

        if len(valid_players) < 20:
            return {"error": "Not enough players with valid market values to train"}

        X, feature_names = self.prepare_features(valid_players)
        y = np.array([p["market_value_eur"] for p in valid_players])

        # Log-transform target (market values are highly skewed)
        y_log = np.log1p(y)

        # Train/test split — time-aware would be better, but we use random for demo
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_log, test_size=0.2, random_state=42
        )

        # Scale features
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        # Train RandomForest
        self.model = RandomForestRegressor(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
        )
        self.model.fit(X_train_scaled, y_train)

        # Evaluate
        y_pred_log = self.model.predict(X_test_scaled)
        y_pred = np.expm1(y_pred_log)
        y_actual = np.expm1(y_test)

        self.metrics = {
            "mae": round(float(mean_absolute_error(y_actual, y_pred)), 2),
            "rmse": round(float(np.sqrt(mean_squared_error(y_actual, y_pred))), 2),
            "r2": round(float(r2_score(y_actual, y_pred)), 4),
            "train_size": len(X_train),
            "test_size": len(X_test),
            "feature_importances": {
                name: round(float(imp), 4)
                for name, imp in sorted(
                    zip(feature_names, self.model.feature_importances_),
                    key=lambda x: x[1], reverse=True
                )
            },
        }

        self.is_trained = True
        return self.metrics

    def predict(self, players: list[dict]) -> list[dict]:
        """
        Predict market values for a list of players.

        Returns list of dicts with:
          - player_id
          - predicted_value
          - actual_value (if available)
          - value_gap (predicted - actual, positive = potentially undervalued)
          - gap_percentage
        """
        if not self.is_trained or self.model is None:
            return [{"error": "Model not trained yet"}]

        X, _ = self.prepare_features(players)
        X_scaled = self.scaler.transform(X)
        y_pred_log = self.model.predict(X_scaled)
        y_pred = np.expm1(y_pred_log)

        results = []
        for i, player in enumerate(players):
            predicted = max(0, float(y_pred[i]))
            actual = player.get("market_value_eur")
            gap = predicted - actual if actual else None
            gap_pct = (gap / actual * 100) if actual and actual > 0 else None

            results.append({
                "player_id": player.get("player_id"),
                "name": player.get("name"),
                "image_url": player.get("image_url"),
                "predicted_value_eur": round(predicted, 2),
                "actual_value_eur": actual,
                "value_gap_eur": round(gap, 2) if gap is not None else None,
                "gap_percentage": round(gap_pct, 2) if gap_pct is not None else None,
                "potentially_undervalued": gap is not None and gap > 0,
            })

        return results

    def save(self, path: Optional[str] = None):
        """Save the trained model to disk."""
        save_dir = path or MODEL_DIR
        os.makedirs(save_dir, exist_ok=True)
        if self.model:
            joblib.dump(self.model, os.path.join(save_dir, "value_model.joblib"))
        if self.scaler:
            joblib.dump(self.scaler, os.path.join(save_dir, "scaler.joblib"))
        if self.label_encoders:
            joblib.dump(self.label_encoders, os.path.join(save_dir, "label_encoders.joblib"))
        with open(os.path.join(save_dir, "metrics.json"), "w") as f:
            json.dump(self.metrics, f, indent=2)

    def load(self, path: Optional[str] = None):
        """Load a trained model from disk."""
        load_dir = path or MODEL_DIR
        model_path = os.path.join(load_dir, "value_model.joblib")
        if os.path.exists(model_path):
            self.model = joblib.load(model_path)
            self.scaler = joblib.load(os.path.join(load_dir, "scaler.joblib"))
            self.label_encoders = joblib.load(os.path.join(load_dir, "label_encoders.joblib"))
            with open(os.path.join(load_dir, "metrics.json")) as f:
                self.metrics = json.load(f)
            self.is_trained = True
            return True
        return False


# Singleton
_model_instance: Optional[MarketValueModel] = None


def get_value_model() -> MarketValueModel:
    global _model_instance
    if _model_instance is None:
        _model_instance = MarketValueModel()
        _model_instance.load()  # Try to load pre-trained model
    return _model_instance
