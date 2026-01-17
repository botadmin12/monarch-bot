from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from sqlalchemy import select
from backend.database.db_setup import async_session
from backend.database.models import User
from backend.config import settings
from bot.keyboards.inline import marketplace_main_kb

router = Router()

async def get_profile_data(tg_id: int):
    """Helper to fetch user and format profile text."""
    async with async_session() as session:
        result = await session.execute(select(User).where(User.tg_id == tg_id))
        user = result.scalar_one_or_none()
        
        if not user:
            return None, None

        ref_link = f"https://t.me/{settings.BOT_USERNAME}?start={user.monarch_id}"
        text = (
            "👤 **Monarch Terminal Profile**\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"👑 **Status:** `{'Premium' if user.is_premium else 'Standard'}`\n"
            f"🆔 **Monarch ID:** `{user.monarch_id}`\n"
            f"💰 **Balance:** `{user.bmx_balance:.2f} bmX`\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "🔗 **Referral Link:**\n"
            f"`{ref_link}`\n\n"
            "🎁 *Share to earn 500 bmX for every recruit.*"
        )
        return text, user

@router.message(Command("profile"))
async def profile_command(message: Message):
    text, _ = await get_profile_data(message.from_user.id)
    if text:
        await message.answer(text, reply_markup=marketplace_main_kb())
    else:
        await message.answer("❌ Profile not found. Please use /start.")

@router.callback_query(F.data == "view_profile")
async def profile_callback(callback: CallbackQuery):
    text, _ = await get_profile_data(callback.from_user.id)
    if text:
        # Edit existing message for a clean UI transition
        await callback.message.edit_caption(caption=text, reply_markup=marketplace_main_kb())
    await callback.answer()