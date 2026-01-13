"""
Telegram bot service for sending messages.
"""
from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from app.config import settings
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class TelegramService:
    """Service for interacting with Telegram Bot API."""
    
    def __init__(self):
        """Initialize Telegram bot instance."""
        self.bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
    
    async def send_rating_request(
        self,
        chat_id: int,
        message_text: Optional[str] = None
    ) -> int:
        """
        Send rating request message with inline keyboard.
        
        Args:
            chat_id: Telegram chat ID
            message_text: Custom message text (uses template if not provided)
            
        Returns:
            Message ID of sent message
        """
        text = message_text or settings.RATING_MESSAGE_TEMPLATE
        
        # Create inline keyboard with rating buttons 1-5
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="1", callback_data="rating_1"),
                InlineKeyboardButton(text="2", callback_data="rating_2"),
                InlineKeyboardButton(text="3", callback_data="rating_3"),
                InlineKeyboardButton(text="4", callback_data="rating_4"),
                InlineKeyboardButton(text="5", callback_data="rating_5"),
            ]
        ])
        
        try:
            message = await self.bot.send_message(
                chat_id=chat_id,
                text=text,
                reply_markup=keyboard
            )
            return message.message_id
        except Exception as e:
            logger.error(f"Failed to send rating request to {chat_id}: {e}")
            raise
    
    async def send_comment_request(
        self,
        chat_id: int,
        message_text: Optional[str] = None
    ) -> int:
        """
        Send comment request message.
        
        Args:
            chat_id: Telegram chat ID
            message_text: Custom message text (uses template if not provided)
            
        Returns:
            Message ID of sent message
        """
        text = message_text or settings.COMMENT_MESSAGE_TEMPLATE
        
        try:
            message = await self.bot.send_message(
                chat_id=chat_id,
                text=text
            )
            return message.message_id
        except Exception as e:
            logger.error(f"Failed to send comment request to {chat_id}: {e}")
            raise
    
    async def close(self):
        """Close bot session."""
        await self.bot.session.close()

