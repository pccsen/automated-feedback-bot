"""
Pydantic schemas for purchase-related endpoints.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class PurchaseCreate(BaseModel):
    """Schema for creating a new purchase."""
    telegram_id: int = Field(..., description="Telegram user ID")
    product_id: str = Field(..., description="Product identifier")
    purchase_date: datetime = Field(..., description="Purchase date and time")
    
    class Config:
        json_schema_extra = {
            "example": {
                "telegram_id": 123456789,
                "product_id": "prod_123",
                "purchase_date": "2024-01-15T10:30:00Z"
            }
        }


class PurchaseResponse(BaseModel):
    """Schema for purchase response."""
    id: int
    user_id: int
    product_id: str
    purchase_date: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True

