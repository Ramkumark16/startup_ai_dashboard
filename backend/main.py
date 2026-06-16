"""
FastAPI application with lifespan context manager.
Initializes all services at startup.
CORS enabled for Streamlit frontend.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import os
import sys

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager.
    Initializes all services on startup, cleans up on shutdown.
    """
    logger.info("=== Starting Startup Intelligence Dashboard Backend ===")

    # Initialize database
    try:
        from backend.database import init_db, SessionLocal
        init_db()
        db_session = SessionLocal()
        logger.info("Database initialized")
    except Exception as e:
        logger.error("Database init failed: %s", e)
        db_session = None

    # Initialize DataService
    try:
        from backend.services.data_service import DataService
        data_service = DataService(db_session=db_session, cache_ttl_hours=6)
        # Load initial data
        initial_data = data_service.get_data()
        logger.info("DataService ready: %d records", len(initial_data))
    except Exception as e:
        logger.error("DataService init failed: %s", e)
        data_service = None

    # Initialize MLService
    try:
        from backend.services.ml_service import MLService
        ml_service = MLService()
        logger.info("MLService ready")
    except Exception as e:
        logger.error("MLService init failed: %s", e)
        ml_service = None

    # Initialize NLPService
    try:
        from backend.services.nlp_service import NLPService
        nlp_service = NLPService()
        logger.info("NLPService ready")
    except Exception as e:
        logger.error("NLPService init failed: %s", e)
        nlp_service = None

    # Initialize ForecastService
    try:
        from backend.services.forecast_service import ForecastService
        forecast_service = ForecastService()
        logger.info("ForecastService ready")
    except Exception as e:
        logger.error("ForecastService init failed: %s", e)
        forecast_service = None

    # Start APScheduler
    try:
        from backend.services.scheduler import start_scheduler
        if data_service:
            start_scheduler(data_service, interval_hours=6)
            logger.info("Scheduler started")
    except Exception as e:
        logger.error("Scheduler init failed: %s", e)

    # Store services in app.state
    app.state.data_service = data_service
    app.state.ml_service = ml_service
    app.state.nlp_service = nlp_service
    app.state.forecast_service = forecast_service
    app.state.db_session = db_session

    logger.info("=== All services initialized ===")

    yield  # App is running

    # Shutdown
    logger.info("Shutting down...")
    try:
        from backend.services.scheduler import stop_scheduler
        stop_scheduler()
    except Exception:
        pass
    if db_session:
        try:
            db_session.close()
        except Exception:
            pass
    logger.info("Shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="AI Startup Ecosystem Intelligence Dashboard",
    description="Production-ready API for startup analytics, ML prediction, NLP analysis, and forecasting",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://localhost:3000",
        "http://0.0.0.0:8501",
        "*",  # Allow all for development
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle all unhandled exceptions."""
    logger.error("Unhandled exception: %s", str(exc), exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": type(exc).__name__,
            "detail": str(exc),
        }
    )


# Health endpoint
@app.get("/health", response_model=None)
async def health_check(request: Request):
    """Health check endpoint."""
    data_service = request.app.state.data_service
    data_points = 0
    last_scraped = None

    if data_service:
        try:
            df = data_service.get_data()
            data_points = len(df)
            last_scraped = data_service.last_scraped.isoformat() if data_service.last_scraped else None
        except Exception:
            pass

    return {
        "status": "ok",
        "data_points": data_points,
        "last_scraped": last_scraped,
    }


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "AI Startup Ecosystem Intelligence Dashboard",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }


# Include API routers
from backend.api.analytics import router as analytics_router
from backend.api.predict import router as predict_router
from backend.api.nlp import router as nlp_router
from backend.api.forecast import router as forecast_router

app.include_router(analytics_router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(predict_router, prefix="/api/predict", tags=["Prediction"])
app.include_router(nlp_router, prefix="/api/nlp", tags=["NLP"])
app.include_router(forecast_router, prefix="/api/forecast", tags=["Forecast"])
