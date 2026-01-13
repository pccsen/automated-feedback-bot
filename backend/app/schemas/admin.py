"""
Pydantic schemas for admin endpoints.
"""
from pydantic import BaseModel, Field
from typing import Optional


class ConfigUpdate(BaseModel):
    """Schema for updating configuration."""
    feedback_interval_m: Optional[int] = Field(None, ge=1, description="First feedback interval in days")
    feedback_interval_n: Optional[int] = Field(None, ge=1, description="Second feedback interval in days")
    feedback_interval_k: Optional[int] = Field(None, ge=1, description="Third feedback interval in days")
    rating_message_template: Optional[str] = Field(None, description="Template for rating request message")
    comment_message_template: Optional[str] = Field(None, description="Template for comment request message")


class ConfigResponse(BaseModel):
    """Schema for configuration response."""
    feedback_interval_m: int
    feedback_interval_n: int
    feedback_interval_k: int
    rating_message_template: str
    comment_message_template: str

