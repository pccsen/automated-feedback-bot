"""
Rating handler for processing user rating selections.
"""
from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import User, Feedback, MessageLog, MessageType, Purchase
from app.config import settings
import logging

logger = logging.getLogger(__name__)

router = Router()


class FeedbackStates(StatesGroup):
    """FSM states for feedback collection flow."""
    waiting_for_comment = State()


@router.callback_query(F.data.startswith("rating_"))
async def process_rating(callback: CallbackQuery, state: FSMContext):
    """
    Handle rating selection from inline keyboard.
    
    Flow:
    1. User clicks rating button (1-5)
    2. Extract rating value
    3. Save rating to database
    4. Ask for comment
    5. Mark message log as answered
    """
    # Extract rating from callback data (e.g., "rating_5" -> 5)
    rating = int(callback.data.split("_")[1])
    
    if rating < 1 or rating > 5:
        await callback.answer("Invalid rating. Please select 1-5.", show_alert=True)
        return
    
    db = SessionLocal()
    try:
        # Get or create user
        user = db.query(User).filter(User.telegram_id == callback.from_user.id).first()
        if not user:
            user = User(
                telegram_id=callback.from_user.id,
                username=callback.from_user.username
            )
            db.add(user)
            db.flush()
        
        # Find the most recent unanswered rating request message log
        message_log = db.query(MessageLog).filter(
            MessageLog.user_id == user.id,
            MessageLog.message_type == MessageType.RATING_REQUEST,
            MessageLog.answered == False
        ).order_by(MessageLog.sent_at.desc()).first()
        
        if not message_log:
            await callback.answer(
                "No active feedback request found. Please wait for a new request.",
                show_alert=True
            )
            return
        
        # Check if feedback already exists for this purchase
        purchase_id = message_log.purchase_id
        existing_feedback = None
        if purchase_id:
            existing_feedback = db.query(Feedback).filter(
                Feedback.user_id == user.id,
                Feedback.purchase_id == purchase_id
            ).first()
        
        if existing_feedback:
            await callback.answer(
                "You've already provided feedback for this purchase.",
                show_alert=True
            )
            return
        
        # Create feedback with rating (comment will be added later)
        feedback = Feedback(
            user_id=user.id,
            purchase_id=purchase_id,
            rating=rating
        )
        db.add(feedback)
        db.flush()
        
        # Store feedback_id in state for comment handler
        await state.update_data(feedback_id=feedback.id, message_log_id=message_log.id)
        await state.set_state(FeedbackStates.waiting_for_comment)
        
        # Ask for comment
        await callback.message.edit_text(
            settings.COMMENT_MESSAGE_TEMPLATE
        )
        
        await callback.answer(f"Thank you for rating {rating}⭐")
        
        logger.info(f"User {user.telegram_id} provided rating {rating}")
        
    except Exception as e:
        logger.error(f"Error processing rating: {e}")
        await callback.answer("An error occurred. Please try again.", show_alert=True)
        db.rollback()
    finally:
        db.close()

