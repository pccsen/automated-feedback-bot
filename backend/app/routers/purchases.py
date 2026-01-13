"""
Purchase router for handling purchase-related endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.purchase import PurchaseCreate, PurchaseResponse
from app.models import User, Purchase
from app.services.scheduler import SchedulerService
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/purchases", tags=["purchases"])


@router.post("", response_model=PurchaseResponse, status_code=status.HTTP_201_CREATED)
async def create_purchase(
    purchase_data: PurchaseCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new purchase and schedule feedback messages.
    
    This endpoint:
    1. Creates or retrieves the user by telegram_id
    2. Creates a new purchase record
    3. Schedules feedback messages at M, N, K day intervals
    """
    # Get or create user
    user = db.query(User).filter(User.telegram_id == purchase_data.telegram_id).first()
    
    if not user:
        # Create new user if doesn't exist
        user = User(telegram_id=purchase_data.telegram_id)
        db.add(user)
        db.flush()  # Flush to get user.id
    
    # Create purchase
    purchase = Purchase(
        user_id=user.id,
        product_id=purchase_data.product_id,
        purchase_date=purchase_data.purchase_date
    )
    db.add(purchase)
    db.commit()
    db.refresh(purchase)
    
    # Schedule feedback messages
    scheduler = SchedulerService()
    try:
        await scheduler.schedule_feedback_messages(db, purchase.id)
    except Exception as e:
        logger.error(f"Failed to schedule feedback messages: {e}")
        # Don't fail the purchase creation if scheduling fails
    finally:
        await scheduler.close()
    
    logger.info(f"Created purchase {purchase.id} for user {user.telegram_id}")
    return purchase

