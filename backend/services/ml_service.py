"""
ML pipeline for startup success prediction.
Uses scikit-learn with a GradientBoostingClassifier.
Auto-trains on startup if no saved model exists.
"""

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import os
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "models", "success_model.joblib")

# Encoding maps for categorical features
SECTOR_ENCODING = {
    "fintech": 0, "saas": 1, "healthtech": 2, "ai_ml": 3,
    "edtech": 4, "cleantech": 5, "biotech": 6, "ecommerce": 7
}
STAGE_ENCODING = {
    "seed": 0, "series_a": 1, "series_b": 2, "series_c": 3, "ipo": 4
}

FEATURE_NAMES = [
    "company_age", "funding_amount_log", "num_investors",
    "sector_encoded", "stage_encoded", "team_size", "revenue_growth"
]


class MLService:
    """ML service for startup success prediction."""

    def __init__(self):
        """Load existing model or train a new one."""
        self.model = None
        self.accuracy = 0.0

        if os.path.exists(MODEL_PATH):
            try:
                self.model = joblib.load(MODEL_PATH)
                logger.info("Loaded ML model from %s", MODEL_PATH)
            except Exception as e:
                logger.warning("Failed to load model: %s. Retraining...", e)
                self._train_default_model()
        else:
            logger.info("No saved model found, training new model...")
            self._train_default_model()

    def _train_default_model(self) -> None:
        """
        Train a GradientBoostingClassifier on synthetic training data.
        
        Features: company_age, funding_amount (log), num_investors,
                  sector_encoded, stage_encoded, team_size, revenue_growth
        Target: success (1 = unicorn/IPO/acquired, 0 = failed/stagnant)
        """
        np.random.seed(42)
        n_samples = 1000

        # Generate synthetic training features
        company_age = np.random.randint(1, 15, size=n_samples).astype(float)
        funding_amount = np.random.lognormal(mean=15.5, sigma=2.0, size=n_samples)
        funding_amount_log = np.log1p(funding_amount)
        num_investors = np.random.randint(1, 15, size=n_samples).astype(float)
        sector_encoded = np.random.randint(0, 8, size=n_samples).astype(float)
        stage_encoded = np.random.randint(0, 5, size=n_samples).astype(float)
        team_size = np.random.randint(2, 500, size=n_samples).astype(float)
        revenue_growth = np.random.normal(40, 50, size=n_samples)
        revenue_growth = np.clip(revenue_growth, -50, 500)

        # Construct feature matrix
        X = np.column_stack([
            company_age, funding_amount_log, num_investors,
            sector_encoded, stage_encoded, team_size, revenue_growth
        ])

        # Generate target variable with realistic correlations
        # Higher funding, more investors, later stage, higher growth -> more likely success
        success_score = (
            0.15 * (funding_amount_log / funding_amount_log.max()) +
            0.15 * (num_investors / num_investors.max()) +
            0.25 * (stage_encoded / 4.0) +
            0.15 * ((revenue_growth + 50) / 550) +
            0.10 * (team_size / team_size.max()) +
            0.10 * (company_age / company_age.max()) +
            0.10 * np.random.random(n_samples)  # noise
        )
        y = (success_score > 0.45).astype(int)

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        # Build pipeline
        pipeline = Pipeline([
            ("scaler", StandardScaler()),
            ("classifier", GradientBoostingClassifier(
                n_estimators=200,
                max_depth=4,
                learning_rate=0.1,
                min_samples_split=5,
                min_samples_leaf=3,
                random_state=42
            ))
        ])

        # Train
        pipeline.fit(X_train, y_train)

        # Evaluate
        y_pred = pipeline.predict(X_test)
        self.accuracy = accuracy_score(y_test, y_pred)
        logger.info("Model trained — Accuracy: %.2f%%", self.accuracy * 100)
        logger.info("Classification report:\n%s", classification_report(y_test, y_pred))

        # Save model
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        joblib.dump(pipeline, MODEL_PATH)
        logger.info("Model saved to %s", MODEL_PATH)

        self.model = pipeline

    def predict(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predict startup success probability.

        Args:
            features: Dict with keys: company_age, funding_amount, num_investors,
                     sector, stage, team_size, revenue_growth

        Returns:
            Dict with success_probability, risk_category, feature_weights, recommendation
        """
        if self.model is None:
            self._train_default_model()

        # Encode categorical features
        sector = str(features.get("sector", "saas")).lower()
        stage = str(features.get("stage", "seed")).lower()
        sector_enc = SECTOR_ENCODING.get(sector, 1)
        stage_enc = STAGE_ENCODING.get(stage, 0)

        # Build feature array
        company_age = float(features.get("company_age", 3))
        funding_amount = float(features.get("funding_amount", 1_000_000))
        funding_amount_log = np.log1p(funding_amount)
        num_investors = float(features.get("num_investors", 2))
        team_size = float(features.get("team_size", 10))
        revenue_growth = float(features.get("revenue_growth", 20))

        features_array = np.array([[
            company_age, funding_amount_log, num_investors,
            float(sector_enc), float(stage_enc), team_size, revenue_growth
        ]])

        # Get probability
        try:
            proba = self.model.predict_proba(features_array)[0]
            success_prob = round(float(proba[1]) * 100, 1) if len(proba) > 1 else round(float(proba[0]) * 100, 1)
        except Exception as e:
            logger.error("Prediction error: %s", e)
            success_prob = 50.0

        # Risk category
        if success_prob >= 70:
            risk_category = "Low"
        elif success_prob >= 40:
            risk_category = "Medium"
        else:
            risk_category = "High"

        # Feature importance explanation
        feature_weights = self._explain_prediction(features_array, success_prob)

        # Generate recommendation
        recommendation = self._generate_recommendation(
            success_prob, risk_category, feature_weights, features
        )

        return {
            "success_probability": success_prob,
            "risk_category": risk_category,
            "feature_weights": feature_weights,
            "recommendation": recommendation,
        }

    def _explain_prediction(self, features_array: np.ndarray, probability: float) -> Dict[str, float]:
        """
        Explain prediction using model's feature importances.

        Returns top factors driving the prediction score as percentage weights.
        """
        try:
            # Get feature importances from the classifier inside the pipeline
            classifier = self.model.named_steps["classifier"]
            importances = classifier.feature_importances_

            # Create importance dict
            importance_dict = {}
            readable_names = {
                "company_age": "Company Age",
                "funding_amount_log": "Funding Amount",
                "num_investors": "Number of Investors",
                "sector_encoded": "Industry Sector",
                "stage_encoded": "Funding Stage",
                "team_size": "Team Size",
                "revenue_growth": "Revenue Growth",
            }

            total_importance = sum(importances)
            for i, feat_name in enumerate(FEATURE_NAMES):
                readable = readable_names.get(feat_name, feat_name)
                pct = round((importances[i] / total_importance) * 100, 1) if total_importance > 0 else 0
                importance_dict[readable] = pct

            # Sort by importance descending
            importance_dict = dict(sorted(importance_dict.items(), key=lambda x: x[1], reverse=True))

            return importance_dict
        except Exception as e:
            logger.error("Error explaining prediction: %s", e)
            return {
                "Funding Amount": 25.0,
                "Funding Stage": 20.0,
                "Revenue Growth": 18.0,
                "Team Size": 15.0,
                "Company Age": 12.0,
                "Number of Investors": 10.0,
            }

    def _generate_recommendation(
        self, prob: float, risk: str, weights: Dict[str, float], features: Dict[str, Any]
    ) -> str:
        """Generate actionable recommendation based on prediction results."""
        recommendations = []

        if prob >= 70:
            recommendations.append(
                f"Strong success potential ({prob}%). This startup shows promising fundamentals."
            )
        elif prob >= 40:
            recommendations.append(
                f"Moderate success potential ({prob}%). There's room for improvement."
            )
        else:
            recommendations.append(
                f"High risk profile ({prob}%). Significant challenges exist."
            )

        # Get top 2 factors
        sorted_weights = sorted(weights.items(), key=lambda x: x[1], reverse=True)
        top_factors = sorted_weights[:2]

        recommendations.append(
            f"Key drivers: {top_factors[0][0]} ({top_factors[0][1]}% impact) and "
            f"{top_factors[1][0]} ({top_factors[1][1]}% impact)."
        )

        # Specific advice based on features
        funding = float(features.get("funding_amount", 0))
        team_size = int(features.get("team_size", 0))
        revenue_growth = float(features.get("revenue_growth", 0))

        if revenue_growth < 20:
            recommendations.append("Consider strategies to accelerate revenue growth.")
        if team_size < 10 and features.get("stage", "seed") in ("series_a", "series_b"):
            recommendations.append("Team expansion may be needed for current funding stage.")
        if funding < 1_000_000 and features.get("stage", "seed") != "seed":
            recommendations.append("Current funding appears low relative to stage — consider next round.")

        return " ".join(recommendations)
