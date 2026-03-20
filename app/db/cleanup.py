"""TTL-based cleanup scheduler for uploaded file data."""

import asyncio
import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.config import settings

logger = logging.getLogger(__name__)
_scheduler = None


def _run_cleanup():
    """Synchronous wrapper for async cleanup."""
    from app.db.postgres import cleanup_expired_tables

    loop = asyncio.new_event_loop()
    try:
        removed = loop.run_until_complete(cleanup_expired_tables())
        if removed > 0:
            logger.info(f"TTL cleanup: removed {removed} expired tables")
    finally:
        loop.close()


def start_cleanup_scheduler():
    """Start the background cleanup scheduler."""
    global _scheduler
    _scheduler = BackgroundScheduler()
    _scheduler.add_job(
        _run_cleanup,
        "interval",
        hours=1,
        id="ttl_cleanup",
    )
    _scheduler.start()
    logger.info(f"TTL cleanup scheduler started (TTL={settings.ttl_hours}h)")


def stop_cleanup_scheduler():
    """Stop the cleanup scheduler."""
    global _scheduler
    if _scheduler:
        _scheduler.shutdown()
