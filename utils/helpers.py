"""
Helper utilities for the startup dashboard.
"""

import os
import json
from typing import Any, Dict, List, Optional
from datetime import datetime


def safe_get(d: dict, key: str, default: Any = None) -> Any:
    """Safely get a value from a dictionary."""
    return d.get(key, default) if isinstance(d, dict) else default


def format_currency(amount: float, decimals: int = 1) -> str:
    """
    Format a number as a currency string.
    
    Examples:
        format_currency(1500000) -> "$1.5M"
        format_currency(2500000000) -> "$2.5B"
    """
    if amount >= 1_000_000_000:
        return f"${amount / 1_000_000_000:.{decimals}f}B"
    elif amount >= 1_000_000:
        return f"${amount / 1_000_000:.{decimals}f}M"
    elif amount >= 1_000:
        return f"${amount / 1_000:.{decimals}f}K"
    else:
        return f"${amount:.0f}"


def normalize_column_names(df):
    """
    Normalize DataFrame column names: lowercase, replace spaces with underscores.
    """
    import pandas as pd
    df.columns = [
        col.lower().strip().replace(" ", "_").replace("-", "_")
        for col in df.columns
    ]
    return df


def ensure_directory(path: str):
    """Create directory if it doesn't exist."""
    os.makedirs(path, exist_ok=True)


def get_project_root() -> str:
    """Get the project root directory."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def validate_dataframe_columns(df, required_columns: List[str]) -> bool:
    """Check if a DataFrame has all required columns."""
    return all(col in df.columns for col in required_columns)


def timestamp_now() -> str:
    """Return current timestamp as ISO string."""
    return datetime.now().isoformat()


SECTOR_COLORS = {
    "fintech": "#6366F1",
    "healthtech": "#EC4899",
    "edtech": "#F59E0B",
    "saas": "#10B981",
    "biotech": "#8B5CF6",
    "cleantech": "#06B6D4",
    "ai_ml": "#EF4444",
    "ecommerce": "#F97316",
}


STAGE_ORDER = ["seed", "series_a", "series_b", "series_c", "ipo"]
