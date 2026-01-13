"""
Entry point for running the Telegram bot.
"""
import asyncio
import logging
from bot.bot import start_bot

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

if __name__ == "__main__":
    asyncio.run(start_bot())

