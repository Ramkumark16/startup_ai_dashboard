"""
SQLAlchemy database setup for the startup dashboard.
Uses SQLite by default with optional PostgreSQL switch.
"""

from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

# Database URL — defaults to SQLite
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///data/dashboard.db")

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    echo=False,
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


class StartupRecord(Base):
    """SQLAlchemy model for cached startup data."""
    __tablename__ = "startups"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, index=True)
    sector = Column(String(100), index=True)
    funding_amount = Column(Float)
    founded_year = Column(Integer)
    location = Column(String(255))
    country = Column(String(100), index=True)
    investors = Column(Text)
    num_investors = Column(Integer)
    stage = Column(String(50))
    team_size = Column(Integer)
    revenue_growth = Column(Float)
    success_probability = Column(Float)
    scraped_at = Column(DateTime, default=datetime.utcnow)


class CacheMetadata(Base):
    """Track when data was last scraped/refreshed."""
    __tablename__ = "cache_metadata"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source = Column(String(100), nullable=False)
    last_scraped = Column(DateTime, default=datetime.utcnow)
    record_count = Column(Integer, default=0)
    status = Column(String(50), default="ok")


def init_db():
    """Create all tables."""
    os.makedirs("data", exist_ok=True)
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get a database session (FastAPI dependency)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
