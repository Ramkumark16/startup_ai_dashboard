"""
Standalone ML training script.
Can be run independently to retrain the success prediction model.

Usage:
    python ml/train.py
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.ml_service import MLService
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)

if __name__ == "__main__":
    print("=" * 60)
    print("  Training Startup Success Prediction Model")
    print("=" * 60)
    print()

    # Remove existing model to force retrain
    from backend.services.ml_service import MODEL_PATH
    if os.path.exists(MODEL_PATH):
        os.remove(MODEL_PATH)
        print(f"Removed existing model: {MODEL_PATH}")

    # Train new model
    service = MLService()
    print()
    print(f"Model saved to: {MODEL_PATH}")
    print(f"Model accuracy: {service.accuracy:.2%}")
    print()

    # Test prediction
    test_features = {
        "company_age": 3,
        "funding_amount": 5_000_000,
        "num_investors": 4,
        "sector": "ai_ml",
        "stage": "series_a",
        "team_size": 25,
        "revenue_growth": 80,
    }
    result = service.predict(test_features)
    print("Test prediction:")
    print(f"  Success Probability: {result['success_probability']}%")
    print(f"  Risk Category: {result['risk_category']}")
    print(f"  Top Factors: {dict(list(result['feature_weights'].items())[:3])}")
    print()
    print("Done!")
