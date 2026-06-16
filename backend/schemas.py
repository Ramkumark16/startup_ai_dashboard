"""
Pydantic v2 schemas for the startup dashboard API.
"""

from pydantic import BaseModel, Field
from typing import Dict, List, Optional


class PredictRequest(BaseModel):
    """Request body for startup success prediction."""
    company_age: int = Field(..., ge=0, le=50, description="Years since founding")
    funding_amount: float = Field(..., ge=0, description="Funding in USD")
    num_investors: int = Field(..., ge=0, le=50, description="Number of investors")
    sector: str = Field(..., description="Industry sector")
    stage: str = Field(..., description="Funding stage: seed, series_a, series_b, series_c, ipo")
    team_size: int = Field(..., ge=1, le=10000, description="Number of employees")
    revenue_growth: float = Field(..., ge=-100, le=1000, description="Revenue growth percentage")


class PredictResponse(BaseModel):
    """Response for startup success prediction."""
    success_probability: float
    risk_category: str
    feature_weights: Dict[str, float]
    recommendation: str


class NLPRequest(BaseModel):
    """Request body for NLP pitch analysis."""
    pitch_text: str = Field(..., min_length=10, description="Startup pitch text to analyze")


class NLPResponse(BaseModel):
    """Response for NLP pitch analysis."""
    sentiment: str
    sentiment_score: float
    keywords: List[str]
    innovation_score: int
    explanation: str
    word_count: int
    readability: str


class AnalyticsOverview(BaseModel):
    """Overview statistics for the dashboard."""
    total_startups: int
    active_sectors: int
    total_funding_billions: float
    avg_success_probability: float
    last_scraped: str


class FundingTrend(BaseModel):
    """Single data point in funding trends."""
    year: int
    total_funding: float
    count: int


class SectorDistribution(BaseModel):
    """Sector funding distribution data."""
    sector: str
    funding: float
    percentage: float
    count: int


class StartupRecord(BaseModel):
    """Individual startup record."""
    name: str
    sector: str
    funding_amount: float
    founded_year: int
    location: Optional[str] = ""
    country: Optional[str] = ""
    investors: Optional[str] = ""
    num_investors: Optional[int] = 0
    stage: Optional[str] = ""
    team_size: Optional[int] = 0
    revenue_growth: Optional[float] = 0.0
    success_probability: Optional[float] = 0.0


class HeatmapPoint(BaseModel):
    """Country-level funding data for geographic heatmap."""
    country: str
    funding: float
    count: int


class ForecastResult(BaseModel):
    """Forecast results for a sector."""
    sector: str
    historical: List[Dict]
    forecast: List[Dict]
    projected_growth_pct: float
    trend: str


class NLQueryRequest(BaseModel):
    """Request for natural language query."""
    query: str = Field(..., min_length=3, description="Natural language question about the data")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    data_points: int
    last_scraped: Optional[str] = None
