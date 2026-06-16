"""
Forecast API routes.
Handles sector-level funding forecasting.
"""

from fastapi import APIRouter, Request, HTTPException, Query
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


def _get_services(request: Request):
    """
    Get data_service and forecast_service from app state.
    Lazily initializes ForecastService if it was None at startup
    (e.g. due to import path issues during lifespan init).
    """
    data_service = request.app.state.data_service
    forecast_service = request.app.state.forecast_service

    if not data_service:
        raise HTTPException(status_code=503, detail="DataService not available")

    # Lazy init: if forecast_service failed at startup, try again now
    if not forecast_service:
        logger.warning("ForecastService is None, attempting lazy initialization...")
        try:
            from backend.services.forecast_service import ForecastService
            forecast_service = ForecastService()
            request.app.state.forecast_service = forecast_service
            logger.info("ForecastService lazily initialized successfully")
        except Exception as e:
            logger.error("ForecastService lazy init failed: %s", e, exc_info=True)
            raise HTTPException(
                status_code=503,
                detail=f"ForecastService initialization failed: {str(e)}"
            )

    return data_service, forecast_service


@router.get("/sectors/list")
async def get_sectors_list(request: Request):
    """
    Get available sectors sorted by total funding.
    """
    try:
        data_service, forecast_service = _get_services(request)

        df = data_service.get_data()
        sectors = forecast_service.get_available_sectors(df)

        return {"sectors": sectors}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error getting sectors: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{sector}")
async def forecast_sector(
    request: Request,
    sector: str,
    years: int = Query(default=3, ge=1, le=3),
):
    """
    Forecast funding for a specific sector.

    Args:
        sector: Sector name
        years: Number of years to forecast (1-3)

    Returns:
        Historical data, forecast with confidence bands, growth projection, trend
    """
    try:
        data_service, forecast_service = _get_services(request)

        df = data_service.get_data()

        # Check if sector exists
        if "sector" in df.columns:
            available = df["sector"].str.lower().unique().tolist()
            if sector.lower() not in available:
                raise HTTPException(
                    status_code=404,
                    detail=f"Sector '{sector}' not found. Available: {available}"
                )

        result = forecast_service.forecast_sector(df, sector, years=years)

        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Forecast error for %s: %s", sector, e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Forecast failed: {str(e)}")
