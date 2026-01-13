"""
Application configuration settings.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/feedback_bot"
    
    # Telegram Bot
    TELEGRAM_BOT_TOKEN: str
    TELEGRAM_WEBHOOK_URL: Optional[str] = None
    
    # Redis (for Celery)
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Feedback scheduling intervals (in days)
    FEEDBACK_INTERVAL_M: int = 3
    FEEDBACK_INTERVAL_N: int = 7
    FEEDBACK_INTERVAL_K: int = 14
    
    # Message templates
    RATING_MESSAGE_TEMPLATE: str = "Please rate our service from 1 to 5"
    COMMENT_MESSAGE_TEMPLATE: str = "Thank you for your rating! Please share your feedback in a comment:"
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

