"""
Pydantic schemas for feedback-related endpoints.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class FeedbackResponse(BaseModel):
    """Schema for feedback response."""
    id: int
    user_id: int
    purchase_id: Optional[int]
    rating: int = Field(..., ge=1, le=5, description="Rating from 1 to 5")
    comment: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

