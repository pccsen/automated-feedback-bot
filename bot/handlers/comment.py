"""
Comment handler for processing user text comments.
"""
from aiogram import Router
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Feedback, MessageLog
from bot.handlers.rating import FeedbackStates
import logging

logger = logging.getLogger(__name__)

router = Router()


@router.message(FeedbackStates.waiting_for_comment)
async def process_comment(message: Message, state: FSMContext):
    """
    Handle text comment from user.
    
    Flow:
    1. User sends text message after rating
    2. Update feedback with comment
    3. Mark message log as answered
    4. Thank user
    """
    comment_text = message.text
    
    if not comment_text or len(comment_text.strip()) == 0:
        await message.answer("Please provide a valid comment.")
        return
    
    data = await state.get_data()
    feedback_id = data.get("feedback_id")
    message_log_id = data.get("message_log_id")
    
    if not feedback_id:
        await message.answer("No active feedback session found. Please start over.")
        await state.clear()
        return
    
    db = SessionLocal()
    try:
        # Update feedback with comment
        feedback = db.query(Feedback).filter(Feedback.id == feedback_id).first()
        if not feedback:
            await message.answer("Feedback not found. Please try again.")
            await state.clear()
            return
        
        feedback.comment = comment_text
        db.flush()
        
        # Mark message log as answered
        if message_log_id:
            message_log = db.query(MessageLog).filter(MessageLog.id == message_log_id).first()
            if message_log:
                message_log.answered = True
        
        db.commit()
        
        # Thank user
        await message.answer(
            "✅ Thank you for your feedback! Your opinion helps us improve our service."
        )
        
        logger.info(f"User {message.from_user.id} completed feedback with comment")
        
    except Exception as e:
        logger.error(f"Error processing comment: {e}")
        await message.answer("An error occurred while saving your comment. Please try again.")
        db.rollback()
    finally:
        await state.clear()
        db.close()

