"""
Pydantic schemas for analytics endpoints.
"""
from pydantic import BaseModel, Field
from typing import List
from datetime import datetime


class KeywordFrequency(BaseModel):
    """Schema for keyword frequency in comments."""
    keyword: str
    count: int


class AnalyticsReport(BaseModel):
    """Schema for weekly analytics report."""
    period_start: datetime
    period_end: datetime
    total_feedback_count: int
    average_rating: float = Field(..., ge=0, le=5)
    rating_distribution: dict[int, int] = Field(..., description="Count of each rating (1-5)")
    most_frequent_keywords: List[KeywordFrequency]
    total_users: int
    feedback_rate: float = Field(..., ge=0, le=100, description="Percentage of users who provided feedback")

