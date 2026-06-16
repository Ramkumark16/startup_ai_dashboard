"""
NLP API routes.
Handles pitch text analysis using NLP service.
"""

from fastapi import APIRouter, Request, HTTPException
from backend.schemas import NLPRequest, NLPResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/analyze", response_model=NLPResponse)
async def analyze_pitch(request: Request, body: NLPRequest):
    """
    Analyze a startup pitch text.

    Returns sentiment, keywords, innovation score, readability, and explanation.
    """
    try:
        nlp_service = request.app.state.nlp_service
        if nlp_service is None:
            raise HTTPException(status_code=503, detail="NLP service not available")

        result = nlp_service.analyze_pitch(body.pitch_text)

        return NLPResponse(
            sentiment=result["sentiment"],
            sentiment_score=result["sentiment_score"],
            keywords=result["keywords"],
            innovation_score=result["innovation_score"],
            explanation=result["explanation"],
            word_count=result["word_count"],
            readability=result["readability"],
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("NLP analysis error: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"NLP analysis failed: {str(e)}")
