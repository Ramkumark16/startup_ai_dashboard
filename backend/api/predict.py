"""
Prediction API routes.
Handles ML-based startup success prediction.
"""

from fastapi import APIRouter, Request, HTTPException
from backend.schemas import PredictRequest, PredictResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/success", response_model=PredictResponse)
async def predict_success(request: Request, body: PredictRequest):
    """
    Predict startup success probability.

    Accepts startup features and returns:
    - success_probability (0-100)
    - risk_category (Low/Medium/High)
    - feature_weights (contribution of each feature)
    - recommendation (actionable advice)
    """
    try:
        ml_service = request.app.state.ml_service
        if ml_service is None:
            raise HTTPException(status_code=503, detail="ML service not available")

        features = {
            "company_age": body.company_age,
            "funding_amount": body.funding_amount,
            "num_investors": body.num_investors,
            "sector": body.sector,
            "stage": body.stage,
            "team_size": body.team_size,
            "revenue_growth": body.revenue_growth,
        }

        result = ml_service.predict(features)

        return PredictResponse(
            success_probability=result["success_probability"],
            risk_category=result["risk_category"],
            feature_weights=result["feature_weights"],
            recommendation=result["recommendation"],
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Prediction error: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")
