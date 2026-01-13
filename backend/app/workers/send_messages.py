"""
Celery worker for sending scheduled feedback messages.
"""
from celery import Celery
from app.config import settings
from app.database import SessionLocal
from app.services.scheduler import SchedulerService
import logging

logger = logging.getLogger(__name__)

# Create Celery app
celery_app = Celery(
    "feedback_bot",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)


@celery_app.task(name="send_due_feedback_messages")
def send_due_feedback_messages():
    """
    Celery task to send all due feedback messages.
    
    This task should be scheduled to run periodically (e.g., every hour)
    to check for and send messages that are due.
    """
    db = SessionLocal()
    scheduler = SchedulerService()
    loop = None
    
    try:
        # Import here to avoid circular imports
        import asyncio
        
        # Create or get event loop for async execution
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        # Run async function in sync context
        sent_count = loop.run_until_complete(scheduler.send_due_messages(db))
        
        logger.info(f"Sent {sent_count} feedback messages")
        return {"sent_count": sent_count}
    except Exception as e:
        logger.error(f"Error in send_due_feedback_messages task: {e}")
        raise
    finally:
        # Close scheduler and database session
        if loop:
            try:
                loop.run_until_complete(scheduler.close())
            except Exception as e:
                logger.error(f"Error closing scheduler: {e}")
        db.close()


# Periodic task configuration (can be set via Celery Beat)
celery_app.conf.beat_schedule = {
    "send-due-messages-every-hour": {
        "task": "send_due_feedback_messages",
        "schedule": 3600.0,  # Every hour
    },
}

