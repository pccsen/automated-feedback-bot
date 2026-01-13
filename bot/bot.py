"""
Main Telegram bot application.
"""
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from app.config import settings
from bot.handlers import start, rating, comment
import logging

logger = logging.getLogger(__name__)


def create_bot() -> tuple[Bot, Dispatcher]:
    """
    Create and configure Telegram bot with all handlers.
    
    Returns:
        Tuple of (Bot, Dispatcher) instances
    """
    # Create bot and dispatcher
    bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Register routers
    dp.include_router(start.router)
    dp.include_router(rating.router)
    dp.include_router(comment.router)
    
    logger.info("Bot initialized with all handlers")
    return bot, dp


async def start_bot():
    """Start polling the bot."""
    bot, dp = create_bot()
    
    try:
        logger.info("Starting bot polling...")
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Error in bot polling: {e}")
        raise
    finally:
        await bot.session.close()

