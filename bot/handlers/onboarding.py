from aiogram import Router, F
from aiogram.filters import CommandStart, CommandObject
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.database.db_setup import async_session
from backend.database.models import User
# Ensure these imports exist in your project structure
from bot.keyboards.inline import language_kb, verify_app_kb 

router = Router()

class OnboardingStates(StatesGroup):
    choosing_lang = State()
    verifying = State()

@router.message(CommandStart())
async def monarch_start(message: Message, command: CommandObject, state: FSMContext):
    """Entry: Handles referrals and sends welcome MP4 animation."""
    async with async_session() as session:
        result = await session.execute(select(User).where(User.tg_id == message.from_user.id))
        user = result.scalar_one_or_none()
        
        # --- Returning User ---
        if user:
            welcome_back_vid = FSInputFile("assets/images/welcome.mp4")
            caption = (
                f"👑 **Welcome Back, Monarch {user.monarch_id}**\n\n"
                f"Your terminal is ready for execution. You have **{user.bmx_balance:.2f} bmX** available."
            )
            try:
                await message.answer_video(video=welcome_back_vid, caption=caption)
            except Exception:
                await message.answer(caption)
            return

    # --- New User: Referral Detection ---
    # Captures BM-XXXX from the link t.me/bot?start=BM-XXXX
    referrer_mid = command.args  
    if referrer_mid:
        await state.update_data(referrer=referrer_mid)

    # --- New User: Welcome Phase ---
    welcome_vid = FSInputFile("assets/images/welcome.mp4")
    await state.set_state(OnboardingStates.choosing_lang)
    
    caption = (
        "👑 **Binary Monarchs Terminal**\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "Initializing secure trading environment...\n\n"
        "**[══🔘════════] 15%**\n"
        "Step 1: Choose your terminal language."
    )
    
    try:
        await message.answer_video(
            video=welcome_vid, 
            caption=caption, 
            reply_markup=language_kb()
        )
    except Exception:
        await message.answer(caption, reply_markup=language_kb())

@router.callback_query(OnboardingStates.choosing_lang, F.data.startswith("lang_"))
async def set_language(callback: CallbackQuery, state: FSMContext):
    """Updates language and moves to verification step."""
    lang_code = callback.data.split("_")[1]
    await state.update_data(user_lang=lang_code)
    
    await state.set_state(OnboardingStates.verifying)
    
    progress_text = (
        "🛡️ **Monarch Security Check**\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "To prevent automated botting, please slide to verify your identity.\n\n"
        "**[══════🔘══] 75%**\n"
        "Step 2: Security Verification"
    )
    
    # Smooth transition: try editing caption, fallback to new message
    try:
        await callback.message.edit_caption(
            caption=progress_text, 
            reply_markup=verify_app_kb()
        )
    except Exception:
        await callback.message.answer(progress_text, reply_markup=verify_app_kb())
    
    await callback.answer()

@router.message(F.web_app_data)
async def handle_verify_success(message: Message, state: FSMContext):
    """Finalizes registration, links referrals, and gifts 100 bmX."""
    data = await state.get_data()
    
    async with async_session() as session:
        # Check if user already exists (safety for rapid clicks)
        existing = await session.execute(select(User).where(User.tg_id == message.from_user.id))
        if existing.scalar_one_or_none():
            return

        # 1. Check if referrer exists in DB
        referrer_id = None
        if "referrer" in data:
            ref_res = await session.execute(
                select(User).where(User.monarch_id == data["referrer"])
            )
            ref_user = ref_res.scalar_one_or_none()
            if ref_user:
                referrer_id = ref_user.id

        # 2. Create the new Monarch entry
        new_monarch = User(
            tg_id=message.from_user.id,
            username=message.from_user.username,
            language=data.get("user_lang", "en"),
            bmx_balance=100.0,
            referred_by=referrer_id
        )
        session.add(new_monarch)
        await session.commit()
        await session.refresh(new_monarch)
        mid = new_monarch.monarch_id

    final_msg = (
        "✅ **Monarch Identity Verified!**\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👑 **Monarch ID:** `{mid}`\n"
        f"💰 **Balance:** `100.00 bmX` (Gifted)\n\n"
        "**[══════════🔘] 100%**\n"
        "Registration Complete. Your kingdom awaits."
    )
    
    await message.answer(final_msg)
    await state.clear()