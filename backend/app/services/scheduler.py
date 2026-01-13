"""
Scheduler service for managing feedback message scheduling.
"""
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models import Purchase, MessageLog, MessageType, User
from app.services.telegram_service import TelegramService
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class SchedulerService:
    """Service for scheduling and sending feedback messages."""
    
    def __init__(self):
        """Initialize scheduler service."""
        self.telegram_service = TelegramService()
        self.intervals = [
            settings.FEEDBACK_INTERVAL_M,
            settings.FEEDBACK_INTERVAL_N,
            settings.FEEDBACK_INTERVAL_K,
        ]
    
    async def schedule_feedback_messages(self, db: Session, purchase_id: int):
        """
        Schedule feedback messages for a purchase at M, N, K day intervals.
        
        This method creates MessageLog entries for future message sending.
        The actual sending is handled by the Celery worker.
        
        Args:
            db: Database session
            purchase_id: ID of the purchase to schedule messages for
        """
        purchase = db.query(Purchase).filter(Purchase.id == purchase_id).first()
        if not purchase:
            logger.warning(f"Purchase {purchase_id} not found")
            return
        
        # Create message logs for each interval
        for interval_days in self.intervals:
            message_log = MessageLog(
                user_id=purchase.user_id,
                purchase_id=purchase.id,
                message_type=MessageType.RATING_REQUEST,
                interval_days=interval_days,
                answered=False
            )
            db.add(message_log)
        
        db.commit()
        logger.info(f"Scheduled feedback messages for purchase {purchase_id}")
    
    async def send_due_messages(self, db: Session):
        """
        Send all feedback messages that are due to be sent.
        
        This checks for messages that should be sent based on:
        - Purchase date + interval days <= current time
        - Message not already sent (answered=False)
        - No duplicate message already sent for this purchase and interval
        
        Args:
            db: Database session
        """
        now = datetime.now(timezone.utc)
        sent_count = 0
        
        # Find all purchases that need feedback messages
        purchases = db.query(Purchase).all()
        
        for purchase in purchases:
            for interval_days in self.intervals:
                # Calculate when this message should be sent
                send_date = purchase.purchase_date + timedelta(days=interval_days)
                
                # Check if message should be sent now
                if send_date <= now:
                    # Check if message already sent for this purchase and interval
                    existing_log = db.query(MessageLog).filter(
                        and_(
                            MessageLog.purchase_id == purchase.id,
                            MessageLog.interval_days == interval_days,
                            MessageLog.message_type == MessageType.RATING_REQUEST
                        )
                    ).first()
                    
                    # Only send if not already sent
                    if not existing_log:
                        try:
                            # Get user
                            user = db.query(User).filter(User.id == purchase.user_id).first()
                            if not user:
                                logger.warning(f"User {purchase.user_id} not found for purchase {purchase.id}")
                                continue
                            
                            # Send rating request
                            await self.telegram_service.send_rating_request(user.telegram_id)
                            
                            # Create message log
                            message_log = MessageLog(
                                user_id=purchase.user_id,
                                purchase_id=purchase.id,
                                message_type=MessageType.RATING_REQUEST,
                                interval_days=interval_days,
                                answered=False
                            )
                            db.add(message_log)
                            db.commit()
                            
                            sent_count += 1
                            logger.info(
                                f"Sent feedback message for purchase {purchase.id} "
                                f"at interval {interval_days} days"
                            )
                        except Exception as e:
                            logger.error(
                                f"Failed to send message for purchase {purchase.id}: {e}"
                            )
                            db.rollback()
        
        logger.info(f"Sent {sent_count} feedback messages")
        return sent_count
    
    async def close(self):
        """Close service connections."""
        await self.telegram_service.close()

