import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from backend.config import settings
from backend.database.db_setup import engine
# Import all handlers
from bot.handlers import onboarding, marketplace, crowdfund, profile, admin

async def main():
    # 1. Setup Logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        stream=sys.stdout,
    )

    # 2. Initialize Bot and Dispatcher
    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
    )
    dp = Dispatcher()

    # 3. Register Routers (Order of precedence)
    dp.include_router(onboarding.router)
    dp.include_router(marketplace.router)
    dp.include_router(crowdfund.router)
    dp.include_router(profile.router)
    dp.include_router(admin.router)
    # 4. Start Polling
    try:
        print(f"👑 Binary Monarchs Terminal: {settings.BOT_USERNAME} is LIVE")
        
        # This line clears any messages sent while the bot was offline
        await bot.delete_webhook(drop_pending_updates=True)
        
        await dp.start_polling(bot)
    finally:
        # 5. Clean Up: Close database and bot connections safely
        await bot.session.close()
        await engine.dispose()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👑 Kingdom Secured. Terminal Offline.")