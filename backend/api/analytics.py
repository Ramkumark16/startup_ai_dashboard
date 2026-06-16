"""
Analytics API routes.
Provides endpoints for dashboard data, funding trends, sector distribution, etc.
"""

from fastapi import APIRouter, Request, HTTPException, Query
from typing import List, Optional
import pandas as pd
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


def _get_data(request: Request) -> pd.DataFrame:
    """Helper to get data from the data service."""
    data_service = request.app.state.data_service
    if data_service is None:
        raise HTTPException(status_code=503, detail="Data service not available")
    return data_service.get_data()


@router.get("/overview")
async def get_overview(request: Request):
    """
    Get dashboard overview statistics.
    Returns total startups, active sectors, total funding, avg success probability.
    """
    try:
        df = _get_data(request)

        total_startups = len(df)
        active_sectors = df["sector"].nunique() if "sector" in df.columns else 0

        total_funding = 0.0
        if "funding_amount" in df.columns:
            total_funding = float(df["funding_amount"].sum())

        avg_success = 0.0
        if "success_probability" in df.columns:
            avg_success = float(df["success_probability"].mean())

        last_scraped = ""
        if hasattr(request.app.state.data_service, "last_scraped") and request.app.state.data_service.last_scraped:
            last_scraped = request.app.state.data_service.last_scraped.isoformat()

        return {
            "total_startups": total_startups,
            "active_sectors": active_sectors,
            "total_funding_billions": round(total_funding / 1_000_000_000, 2),
            "avg_success_probability": round(avg_success, 1),
            "last_scraped": last_scraped,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error in overview: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/funding-trends")
async def get_funding_trends(request: Request):
    """
    Get yearly funding totals for Plotly line chart.
    Returns list of {year, total_funding, count}.
    """
    try:
        df = _get_data(request)

        if "founded_year" not in df.columns or "funding_amount" not in df.columns:
            return {"trends": []}

        df = df.dropna(subset=["founded_year", "funding_amount"])
        df["founded_year"] = df["founded_year"].astype(int)
        yearly = df.groupby("founded_year").agg(
            total_funding=("funding_amount", "sum"),
            count=("name", "count")
        ).reset_index()
        yearly.columns = ["year", "total_funding", "count"]
        yearly = yearly.sort_values("year")

        trends = [
            {
                "year": int(row["year"]),
                "total_funding": float(row["total_funding"]),
                "count": int(row["count"]),
            }
            for _, row in yearly.iterrows()
        ]

        return {"trends": trends}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error in funding-trends: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sector-distribution")
async def get_sector_distribution(request: Request):
    """
    Get sector funding distribution for pie/donut chart.
    Returns list of {sector, funding, percentage, count}.
    """
    try:
        df = _get_data(request)

        if "sector" not in df.columns or "funding_amount" not in df.columns:
            return {"distribution": []}

        sector_agg = df.groupby("sector").agg(
            funding=("funding_amount", "sum"),
            count=("name", "count")
        ).reset_index()

        total_funding = sector_agg["funding"].sum()

        distribution = []
        for _, row in sector_agg.iterrows():
            pct = (row["funding"] / total_funding * 100) if total_funding > 0 else 0
            distribution.append({
                "sector": str(row["sector"]),
                "funding": float(row["funding"]),
                "percentage": round(pct, 1),
                "count": int(row["count"]),
            })

        distribution.sort(key=lambda x: x["funding"], reverse=True)

        return {"distribution": distribution}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error in sector-distribution: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/top-startups")
async def get_top_startups(
    request: Request,
    limit: int = Query(default=50, ge=1, le=500),
    sector: Optional[str] = Query(default=None),
    stage: Optional[str] = Query(default=None),
    min_funding: Optional[float] = Query(default=None),
    max_funding: Optional[float] = Query(default=None),
    min_year: Optional[int] = Query(default=None),
    max_year: Optional[int] = Query(default=None),
):
    """
    Get top startups sorted by funding, with optional filters.
    """
    try:
        df = _get_data(request)

        # Apply filters
        if sector and "sector" in df.columns:
            sectors = [s.strip().lower() for s in sector.split(",")]
            df = df[df["sector"].str.lower().isin(sectors)]

        if stage and "stage" in df.columns:
            stages = [s.strip().lower() for s in stage.split(",")]
            df = df[df["stage"].str.lower().isin(stages)]

        if min_funding is not None and "funding_amount" in df.columns:
            df = df[df["funding_amount"] >= min_funding]

        if max_funding is not None and "funding_amount" in df.columns:
            df = df[df["funding_amount"] <= max_funding]

        if min_year is not None and "founded_year" in df.columns:
            df = df[df["founded_year"] >= min_year]

        if max_year is not None and "founded_year" in df.columns:
            df = df[df["founded_year"] <= max_year]

        # Sort by funding
        if "funding_amount" in df.columns:
            df = df.sort_values("funding_amount", ascending=False)

        # Limit results
        df = df.head(limit)

        # Convert to records — handle NaN values safely
        import math
        records = []
        for _, row in df.iterrows():
            def safe_int(val, default=0):
                try:
                    if val is None or (isinstance(val, float) and math.isnan(val)):
                        return default
                    return int(val)
                except (ValueError, TypeError):
                    return default

            def safe_float(val, default=0.0):
                try:
                    if val is None or (isinstance(val, float) and math.isnan(val)):
                        return default
                    return float(val)
                except (ValueError, TypeError):
                    return default

            def safe_str(val, default=""):
                if val is None or (isinstance(val, float) and math.isnan(val)):
                    return default
                return str(val)

            records.append({
                "name": safe_str(row.get("name", "")),
                "sector": safe_str(row.get("sector", "")),
                "funding_amount": safe_float(row.get("funding_amount", 0)),
                "founded_year": safe_int(row.get("founded_year", 2020)),
                "location": safe_str(row.get("location", "")),
                "country": safe_str(row.get("country", "")),
                "investors": safe_str(row.get("investors", "")),
                "num_investors": safe_int(row.get("num_investors", 0)),
                "stage": safe_str(row.get("stage", "")),
                "team_size": safe_int(row.get("team_size", 0)),
                "revenue_growth": safe_float(row.get("revenue_growth", 0)),
                "success_probability": safe_float(row.get("success_probability", 0)),
            })

        return {"startups": records, "total": len(records)}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error in top-startups: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/heatmap")
async def get_heatmap(request: Request):
    """
    Get country-level funding density for geographic heatmap.
    Returns list of {country, funding, count}.
    """
    try:
        df = _get_data(request)

        if "country" not in df.columns or "funding_amount" not in df.columns:
            return {"heatmap": []}

        country_agg = df.groupby("country").agg(
            funding=("funding_amount", "sum"),
            count=("name", "count")
        ).reset_index()

        heatmap = [
            {
                "country": str(row["country"]),
                "funding": float(row["funding"]),
                "count": int(row["count"]),
            }
            for _, row in country_agg.iterrows()
        ]

        heatmap.sort(key=lambda x: x["funding"], reverse=True)

        return {"heatmap": heatmap}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error in heatmap: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/refresh")
async def refresh_data(request: Request):
    """
    Trigger a forced data refresh/scrape.
    Returns the new data count.
    """
    try:
        data_service = request.app.state.data_service
        if data_service is None:
            raise HTTPException(status_code=503, detail="Data service not available")

        df = data_service.get_data(force_refresh=True)

        return {
            "status": "ok",
            "message": "Data refreshed successfully",
            "record_count": len(df),
            "last_scraped": data_service.last_scraped.isoformat() if data_service.last_scraped else None,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error refreshing data: %s", e)
        raise HTTPException(status_code=500, detail=str(e))
