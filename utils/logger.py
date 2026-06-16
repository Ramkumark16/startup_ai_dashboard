"""
Centralized logging configuration for the startup dashboard.
"""

import logging
import sys
from datetime import datetime


def get_logger(name: str, level: str = "INFO") -> logging.Logger:
    """
    Create and return a configured logger instance.
    
    Args:
        name: Logger name (typically __name__ of calling module)
        level: Logging level string (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logging.Logger instance
    """
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        logger.setLevel(getattr(logging, level.upper(), logging.INFO))
        
        # Console handler with formatting
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, level.upper(), logging.INFO))
        
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # Prevent duplicate log messages
        logger.propagate = False
    
    return logger


def setup_root_logger(level: str = "INFO"):
    """Configure the root logger for the application."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout
    )
