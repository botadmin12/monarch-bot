from aiogram import Router, F
from aiogram.types import CallbackQuery
from sqlalchemy import select, update
from backend.database.db_setup import async_session
from backend.database.models import User, Pool, PoolContribution, UserBotAccess
from bot.keyboards.inline import pool_action_kb

router = Router()

@router.callback_query(F.data == "view_pools")
async def list_pools(callback: CallbackQuery):
    """Shows all active crowdfunding targets."""
    async with async_session() as session:
        stmt = select(Pool).where(Pool.status == "active")
        result = await session.execute(stmt)
        pools = result.scalars().all()
        
    if not pools:
        await callback.answer("No active pools at the moment.", show_alert=True)
        return

    # For simplicity, showing the first active pool
    pool = pools[0]
    percent = (pool.current_funding / pool.goal_bmx) * 100
    
    text = (
        f"🌊 **Crowdfund: {pool.title}**\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📝 {pool.description}\n\n"
        f"💰 **Progress:** `{pool.current_funding:.2f}` / `{pool.goal_bmx:.2f} bmX`\n"
        f"📊 **Completion:** `{percent:.1f}%`"
    )
    
    await callback.message.edit_caption(caption=text, reply_markup=pool_action_kb(pool.id))

@router.callback_query(F.data.startswith("pool_pay_"))
async def contribute_to_pool(callback: CallbackQuery):
    """Deducts 10 bmX from user and adds to pool."""
    pool_id = int(callback.data.split("_")[2])
    amount = 10.0 # Standard contribution unit
    
    async with async_session() as session:
        # 1. Get User & Pool
        user_res = await session.execute(select(User).where(User.tg_id == callback.from_user.id))
        user = user_res.scalar_one()
        pool = await session.get(Pool, pool_id)

        # 2. Check Balance
        if user.bmx_balance < amount:
            await callback.answer("❌ Insufficient bmX balance!", show_alert=True)
            return

        # 3. Process Transaction
        user.bmx_balance -= amount
        pool.current_funding += amount
        
        # 4. Log Contribution
        contribution = PoolContribution(user_id=user.id, pool_id=pool.id, amount_bmx=amount)
        session.add(contribution)
        
        # 5. Check if Goal Reached
        if pool.current_funding >= pool.goal_bmx:
            pool.status = "reached"
            # Logic to unlock for all contributors would go here
        
        await session.commit()
        await callback.answer(f"✅ Contributed {amount} bmX!", show_alert=True)
        
    # Refresh the view
    await list_pools(callback)