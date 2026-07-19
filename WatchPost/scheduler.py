from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from config import Config
from news_monitor import check_news_for_events
import logging
import atexit

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

scheduler = None


def start_scheduler(app):
    """
    Start the background scheduler for news monitoring
    
    Args:
        app: Flask application instance (needed for app context)
    """
    global scheduler
    
    if scheduler is not None:
        logger.warning("Scheduler already running")
        return
    
    scheduler = BackgroundScheduler()
    
    # Wrap the news check function with Flask app context
    def check_with_context():
        with app.app_context():
            check_news_for_events()
    
    # Schedule news checks at configured interval
    scheduler.add_job(
        func=check_with_context,
        trigger=IntervalTrigger(minutes=Config.CHECK_INTERVAL_MINUTES),
        id='news_check_job',
        name='Check news for events',
        replace_existing=True
    )
    
    scheduler.start()
    logger.info(f"Scheduler started - checking news every {Config.CHECK_INTERVAL_MINUTES} minutes")
    
    # Shut down the scheduler when exiting the app
    atexit.register(lambda: scheduler.shutdown())


def stop_scheduler():
    """Stop the background scheduler"""
    global scheduler
    if scheduler is not None:
        scheduler.shutdown()
        scheduler = None
        logger.info("Scheduler stopped")
