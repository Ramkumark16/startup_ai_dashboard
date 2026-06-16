"""
APScheduler setup for periodic data scraping.
Uses BackgroundScheduler to avoid blocking FastAPI.
"""

from apscheduler.schedulers.background import BackgroundScheduler
import logging

logger = logging.getLogger(__name__)

_scheduler: BackgroundScheduler = None


def start_scheduler(data_service, interval_hours: int = 6):
    """
    Start the background scheduler for periodic data scraping.

    Args:
        data_service: DataService instance to call for scraping
        interval_hours: Hours between scrape runs
    """
    global _scheduler

    if _scheduler is not None:
        logger.warning("Scheduler already running")
        return

    _scheduler = BackgroundScheduler(daemon=True)

    def scrape_job():
        """Scheduled scraping job."""
        try:
            logger.info("Scheduled scrape starting...")
            df = data_service.get_data(force_refresh=True)
            logger.info("Scheduled scrape complete: %d records", len(df))
        except Exception as e:
            logger.error("Scheduled scrape failed: %s", e)

    _scheduler.add_job(
        scrape_job,
        trigger="interval",
        hours=interval_hours,
        id="data_scrape",
        name="Periodic Data Scrape",
        replace_existing=True,
    )

    _scheduler.start()
    logger.info("Background scheduler started (interval: %d hours)", interval_hours)


def stop_scheduler():
    """Stop the background scheduler."""
    global _scheduler
    if _scheduler:
        _scheduler.shutdown(wait=False)
        _scheduler = None
        logger.info("Background scheduler stopped")
