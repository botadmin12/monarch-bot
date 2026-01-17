import asyncio
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from sqlalchemy import select, func

from backend.database.db_setup import async_session
from backend.database.models import User, BotStrategy, UserBotAccess
from backend.config import settings
from bot.keyboards.inline import admin_dashboard_kb

router = Router()

class AdminStates(StatesGroup):
    waiting_for_broadcast = State()

# --- ENTRY POINT ---
@router.message(Command("admin"))
async def show_admin_dashboard(message: Message):
    """Secure entrance to the Admin Dashboard."""
    if message.from_user.id not in settings.ADMIN_IDS:
        return # Silent fail for non-admins

    await message.answer(
        "👑 **Monarch Admin Terminal**\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "Welcome, Commander. Select a module to manage the kingdom.",
        reply_markup=admin_dashboard_kb()
    )

# --- MODULE: STATISTICS ---
@router.callback_query(F.data == "adm_view_stats")
async def view_stats(callback: CallbackQuery):
    async with async_session() as session:
        # Count total users
        user_count = await session.scalar(select(func.count(User.id)))
        # Count total bot accesses granted
        access_count = await session.scalar(select(func.count(UserBotAccess.id)))
        
    stats_text = (
        "📊 **Kingdom Analytics**\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👥 Total Monarchs: `{user_count}`\n"
        f"🔓 Bots Unlocked: `{access_count}`\n"
        f"💰 Total bmX Circulating: `Coming Soon`"
    )
    await callback.message.edit_text(stats_text, reply_markup=admin_dashboard_kb())

# --- MODULE: BROADCAST (Button Driven) ---
@router.callback_query(F.data == "adm_start_broadcast")
async def prep_broadcast(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AdminStates.waiting_for_broadcast)
    await callback.message.edit_text(
        "📢 **Broadcast Mode**\n\n"
        "Send me the message you want to blast to all users.\n"
        "You can include photos, formatting, or links.\n\n"
        "Type /cancel to abort.",
        reply_markup=None
    )

@router.message(AdminStates.waiting_for_broadcast)
async def perform_broadcast(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Broadcast cancelled.", reply_markup=admin_dashboard_kb())
        return

    async with async_session() as session:
        users = (await session.execute(select(User.tg_id))).scalars().all()

    sent = 0
    await message.answer(f"🚀 Dispatching to {len(users)} users...")
    
    for uid in users:
        try:
            await message.copy_to(chat_id=uid)
            sent += 1
            if sent % 25 == 0: await asyncio.sleep(1)
        except Exception: pass

    await state.clear()
    await message.answer(f"✅ Successfully notified {sent} Monarchs.", reply_markup=admin_dashboard_kb())

# --- MODULE: APPROVALS (The Logic from Marketplace) ---
@router.callback_query(F.data.startswith("adm_app_"))
async def approve_access(callback: CallbackQuery, bot: Bot):
    _, _, user_id, bot_id = callback.data.split("_")
    async with async_session() as session:
        # Grant Logic
        new_access = UserBotAccess(user_id=int(user_id), bot_id=int(bot_id))
        session.add(new_access)
        user = await session.get(User, int(user_id))
        strategy = await session.get(BotStrategy, int(bot_id))
        await session.commit()

    await callback.message.edit_text(f"✅ Granted: {user.username} -> {strategy.name}")
    await bot.send_message(user.tg_id, f"🎊 **Access Granted!**\nYou can now download `{strategy.name}` in the Market.")

@router.callback_query(F.data.startswith("adm_dec_"))
async def decline_access(callback: CallbackQuery, bot: Bot):
    user_id = int(callback.data.split("_")[2])
    await callback.message.edit_text("❌ Request Declined.")
    # (Optional: send notify to user)
