from typing import Optional, List, Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.database.models import User, BotStrategy, UserBotAccess

async def get_or_create_user(
    session: AsyncSession, 
    tg_id: int, 
    username: Optional[str] = None, 
    referrer_id: Optional[str] = None
) -> User:
    """
    Fetches a user by Telegram ID or creates a new one.
    Handles referral logic if a monarch_id is provided.
    """
    # 1. Check if user exists
    stmt = select(User).where(User.tg_id == tg_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()

    if user:
        return user

    # 2. If not, handle referral logic
    parent_id = None
    if referrer_id:
        ref_stmt = select(User.id).where(User.monarch_id == referrer_id)
        parent_result = await session.execute(ref_stmt)
        parent_id = parent_result.scalar_one_or_none()

    # 3. Create new user
    new_user = User(
        tg_id=tg_id,
        username=username,
        referred_by=parent_id,
        bmx_balance=100.0  # Starting bonus
    )
    
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    return new_user

async def get_active_bots(session: AsyncSession) -> Sequence[BotStrategy]:
    """Returns all available bot strategies."""
    stmt = select(BotStrategy)
    result = await session.execute(stmt)
    return result.scalars().all()

async def check_user_access(session: AsyncSession, user_id: int, bot_id: int) -> bool:
    """Checks if a user has unlocked a specific premium bot."""
    # First check if the bot is actually premium
    bot_stmt = select(BotStrategy).where(BotStrategy.id == bot_id)
    bot = (await session.execute(bot_stmt)).scalar_one_or_none()
    
    if not bot or not bot.is_premium:
        return True # Free bots are accessible to all
        
    # Check for access record
    access_stmt = select(UserBotAccess).where(
        UserBotAccess.user_id == user_id,
        UserBotAccess.bot_id == bot_id
    )
    access = (await session.execute(access_stmt)).scalar_one_or_none()
    return access is not None