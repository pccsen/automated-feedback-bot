"""
MessageLog model for tracking sent Telegram messages.
"""
from sqlalchemy import Column, BigInteger, String, DateTime, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class MessageType(str, enum.Enum):
    """Enum for different types of messages sent to users."""
    RATING_REQUEST = "rating_request"
    COMMENT_REQUEST = "comment_request"
    REMINDER = "reminder"


class MessageLog(Base):
    """MessageLog model tracking all messages sent to users."""
    
    __tablename__ = "message_logs"
    
    id = Column(BigInteger, primary_key=True, index=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)
    purchase_id = Column(BigInteger, ForeignKey("purchases.id"), nullable=True, index=True)
    message_type = Column(SQLEnum(MessageType), nullable=False, index=True)
    sent_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    answered = Column(Boolean, default=False, nullable=False, index=True)
    interval_days = Column(BigInteger, nullable=True)  # Which interval this message was sent for (M, N, or K)
    
    # Relationships
    user = relationship("User", back_populates="message_logs")

