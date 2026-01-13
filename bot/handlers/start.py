"""
Start command handler for Telegram bot.
"""
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
import logging

logger = logging.getLogger(__name__)

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message):
    """
    Handle /start command.
    Welcome message when user starts the bot.
    """
    await message.answer(
        "👋 Welcome to the Feedback Bot!\n\n"
        "This bot collects feedback about your purchases. "
        "You'll receive rating requests after your purchases."
    )
    logger.info(f"User {message.from_user.id} started the bot")

