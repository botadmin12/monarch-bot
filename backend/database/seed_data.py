import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database.db_setup import async_session
from backend.database.models import BotStrategy, Pool

async def seed_initial_data():
    async with async_session() as session:
        async with session.begin():
            # 1. Add some Bots
            free_bot = BotStrategy(
                name="Volatility Scalper (Free)",
                description="Low-risk scalping strategy for Volatility 100 (1s) index.",
                category="Volatility",
                is_premium=False,
                price_bmx=0.0,
                file_path="assets/bots/vol_scalper_v1.xml",
                win_rate_display="68%"
            )

            premium_bot = BotStrategy(
                name="Crash/Boom Hunter Pro",
                description="High-frequency spikes detection for Crash 500.",
                category="Crash/Boom",
                is_premium=True,
                price_bmx=500.0,
                file_path="assets/bots/cb_hunter_pro.xml",
                win_rate_display="82%"
            )

            session.add_all([free_bot, premium_bot])
            # Flush to get IDs for the pool
            await session.flush()

            # 2. Add an active Crowdfund Pool for the Premium Bot
            new_pool = Pool(
                title="Unlock CB Hunter Pro",
                description="Join forces to unlock the Crash/Boom Hunter Pro for everyone!",
                goal_bmx=2500.0,
                current_funding=150.0,
                status="active",
                target_bot_id=premium_bot.id
            )
            
            session.add(new_pool)

        print("🌱 Seeding Complete: Bots and Pools added.")

if __name__ == "__main__":
    asyncio.run(seed_initial_data())