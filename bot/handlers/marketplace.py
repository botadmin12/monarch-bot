from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery, FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.database.db_setup import async_session
from backend.database.models import BotStrategy, UserBotAccess, User
from backend.config import settings

router = Router()

# --- Helper to build the keyboard based on access status ---
def get_marketplace_kb(bots=None, has_access=False, bot_id=None, is_premium=False):
    kb = InlineKeyboardBuilder()
    
    if bots:  # Main List View
        for bot in bots:
            icon = "💎" if bot.is_premium else "🆓"
            kb.button(text=f"{icon} {bot.name}", callback_data=f"bot_det_{bot.id}")
    else:  # Specific Bot Detail View
        if has_access:
            kb.button(text="📥 Download Strategy", callback_data=f"dl_bot_{bot_id}")
        elif is_premium:
            kb.button(text="🔑 Request Access Token", callback_data=f"req_bot_{bot_id}")
        else:
            # For free bots that aren't premium
            kb.button(text="📥 Get Free Strategy", callback_data=f"dl_bot_{bot_id}")
            
    kb.button(text="⬅️ Back to Market", callback_data="view_bots")
    kb.adjust(1)
    return kb.as_markup()

# --- 1. Display List of Bots ---
@router.callback_query(F.data == "view_bots")
async def list_bots(callback: CallbackQuery):
    async with async_session() as session:
        result = await session.execute(select(BotStrategy))
        bots = result.scalars().all()
    
    await callback.message.edit_caption(
        caption="🤖 **Binary Monarchs: Marketplace**\n\nSelect a strategy to view performance specs or request access tokens.",
        reply_markup=get_marketplace_kb(bots=bots)
    )
    await callback.answer()

# --- 2. Display Bot Details ---
@router.callback_query(F.data.startswith("bot_det_"))
async def bot_details(callback: CallbackQuery):
    bot_id = int(callback.data.split("_")[2])
    
    async with async_session() as session:
        # Fetch bot and user
        bot = await session.get(BotStrategy, bot_id)
        user_stmt = select(User).where(User.tg_id == callback.from_user.id)
        user = (await session.execute(user_stmt)).scalar_one()
        
        # Check for existing access
        access_stmt = select(UserBotAccess).where(
            UserBotAccess.user_id == user.id, 
            UserBotAccess.bot_id == bot.id
        )
        has_access = (await session.execute(access_stmt)).scalar_one_or_none() is not None

    status_tag = "✅ GRANTED" if (not bot.is_premium or has_access) else "🔒 RESTRICTED"
    
    text = (
        f"🤖 **Strategy:** {bot.name}\n"
        f"🏷 **Access:** `{status_tag}`\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📊 **Win Rate:** `{bot.win_rate_display}`\n"
        f"📁 **Category:** `{bot.category}`\n\n"
        f"📝 **Description:**\n{bot.description}\n\n"
        f"💰 **Price:** `{bot.price_bmx if bot.is_premium else 'FREE'} bmX`"
    )

    await callback.message.edit_caption(
        caption=text, 
        reply_markup=get_marketplace_kb(
            has_access=has_access, 
            bot_id=bot.id, 
            is_premium=bot.is_premium
        )
    )
    await callback.answer()

# --- 3. Request Access (Notifies Admin) ---
@router.callback_query(F.data.startswith("req_bot_"))
async def request_bot_access(callback: CallbackQuery, bot: Bot):
    bot_id = int(callback.data.split("_")[2])
    
    async with async_session() as session:
        strategy = await session.get(BotStrategy, bot_id)
        user_stmt = select(User).where(User.tg_id == callback.from_user.id)
        user = (await session.execute(user_stmt)).scalar_one()

    # Confirm to User
    await callback.answer("⏳ Request Sent! Admin will verify and grant access.", show_alert=True)

    # Notify Admins
    admin_kb = InlineKeyboardBuilder()
    # Data format: adm_app_{user_id_in_db}_{bot_id_in_db}
    admin_kb.button(text="✅ Grant Access", callback_data=f"adm_app_{user.id}_{bot_id}")
    admin_kb.button(text="❌ Decline", callback_data=f"adm_dec_{user.id}")
    
    for admin_id in settings.ADMIN_IDS:
        try:
            await bot.send_message(
                admin_id,
                f"🚨 **NEW ACCESS REQUEST**\n"
                f"👤 **User:** {user.username or user.tg_id}\n"
                f"🤖 **Bot:** {strategy.name}\n"
                f"💰 **Token Value:** {strategy.price_bmx} bmX\n\n"
                "Please verify payment/rank before granting access.",
                reply_markup=admin_kb.as_markup()
            )
        except Exception as e:
            print(f"Failed to notify admin {admin_id}: {e}")

# --- 4. Secure File Download ---
@router.callback_query(F.data.startswith("dl_bot_"))
async def download_bot_file(callback: CallbackQuery):
    bot_id = int(callback.data.split("_")[2])
    
    async with async_session() as session:
        bot_strategy = await session.get(BotStrategy, bot_id)
        # Double check access in DB before sending
        user_stmt = select(User).where(User.tg_id == callback.from_user.id)
        user = (await session.execute(user_stmt)).scalar_one()
        access_stmt = select(UserBotAccess).where(
            UserBotAccess.user_id == user.id, 
            UserBotAccess.bot_id == bot_id
        )
        has_access = (await session.execute(access_stmt)).scalar_one_or_none() is not None

    if not has_access and bot_strategy.is_premium:
        await callback.answer("🔒 Access Denied. Request a token first.", show_alert=True)
        return

    # Send the file from the assets/bots folder
    try:
        file = FSInputFile(bot_strategy.file_path)
        await callback.message.answer_document(
            document=file, 
            caption=f"👑 **{bot_strategy.name}**\n\nYour binary strategy file is ready for execution."
        )
        await callback.answer("File Sent!")
    except Exception:
        await callback.answer("❌ File error. Contact Admin.", show_alert=True)