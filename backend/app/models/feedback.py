"""
Feedback model for storing user ratings and comments.
"""
from sqlalchemy import Column, BigInteger, Integer, String, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Feedback(Base):
    """Feedback model representing user feedback (rating + comment)."""
    
    __tablename__ = "feedbacks"
    
    id = Column(BigInteger, primary_key=True, index=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)
    purchase_id = Column(BigInteger, ForeignKey("purchases.id"), nullable=True, index=True)
    rating = Column(Integer, nullable=False)  # 1-5
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    user = relationship("User", back_populates="feedbacks")
    
    # Ensure one feedback per purchase (if purchase_id is provided)
    __table_args__ = (
        UniqueConstraint('user_id', 'purchase_id', name='unique_user_purchase_feedback'),
    )

