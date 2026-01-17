from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardMarkup, WebAppInfo
from backend.config import settings

# ------------------------------------------------------------------
# 1. ONBOARDING KEYBOARDS
# ------------------------------------------------------------------
def language_kb() -> InlineKeyboardMarkup:
    """Creates a high-end language selection grid."""
    kb = InlineKeyboardBuilder()
    kb.button(text="🇬🇧 English", callback_data="lang_en")
    kb.button(text="🇪🇸 Español", callback_data="lang_es")
    kb.button(text="🇫🇷 Français", callback_data="lang_fr")
    kb.button(text="🇨🇳 中文", callback_data="lang_zh")
    kb.button(text="🇮🇳 हिन्दी", callback_data="lang_hi")
    
    kb.adjust(2, 2, 1)
    return kb.as_markup()

def verify_app_kb() -> InlineKeyboardMarkup:
    """The 'Web3' Slide-to-Verify Button."""
    kb = InlineKeyboardBuilder()
    kb.button(
        text="🛡️ Slide to Verify", 
        web_app=WebAppInfo(url=f"{settings.MINI_APP_URL}/verify")
    )
    return kb.as_markup()

# ------------------------------------------------------------------
# 2. MARKETPLACE & TERMINAL KEYBOARDS
# ------------------------------------------------------------------
def marketplace_main_kb() -> InlineKeyboardMarkup:
    """Main hub for browsing bots and pools."""
    kb = InlineKeyboardBuilder()
    kb.button(text="🤖 Browse Bots", callback_data="view_bots")
    kb.button(text="🌊 Crowdfund Pools", callback_data="view_pools")
    kb.button(text="👤 Profile", callback_data="view_profile")
    kb.button(text="💰 Wallet", callback_data="view_wallet")
    
    kb.adjust(2)
    return kb.as_markup()

def bot_selection_kb(bots=None, has_access=False, bot_id=None, is_premium=False) -> InlineKeyboardMarkup:
    """
    Handles both the list of all bots and the specific detail buttons.
    """
    kb = InlineKeyboardBuilder()
    
    # CASE A: List View (Showing all available bots)
    if bots is not None:
        for bot in bots:
            icon = "💎" if bot.is_premium else "🆓"
            kb.button(text=f"{icon} {bot.name}", callback_data=f"bot_det_{bot.id}")
    
    # CASE B: Detail View (Showing action buttons for a specific bot)
    elif bot_id is not None:
        if has_access:
            kb.button(text="📥 Download Strategy", callback_data=f"dl_bot_{bot_id}")
        elif is_premium:
            kb.button(text="🔑 Request Access Token", callback_data=f"req_bot_{bot_id}")
        else:
            # Free bots that haven't been 'unlocked' yet
            kb.button(text="📥 Get Free Strategy", callback_data=f"dl_bot_{bot_id}")

    # Navigation
    kb.button(text="⬅️ Back to Market", callback_data="view_bots")
    kb.button(text="🏠 Main Menu", callback_data="market_main")
    
    kb.adjust(1)
    return kb.as_markup()

# ------------------------------------------------------------------
# 3. CROWDFUNDING KEYBOARDS
# ------------------------------------------------------------------
def pool_action_kb(pool_id: int) -> InlineKeyboardMarkup:
    """Buttons for an active Crowdfund Pool."""
    kb = InlineKeyboardBuilder()
    kb.button(text="🤝 Contribute 10 bmX", callback_data=f"pool_pay_{pool_id}")
    kb.button(text="📊 My Contribution", callback_data=f"pool_stats_{pool_id}")
    kb.button(text="⬅️ Back to Pools", callback_data="view_pools")
    
    kb.adjust(1)
    return kb.as_markup()

# ... existing imports and functions ...
# ------------------------------------------------------------------
# 4. ADMIN DASHBOARD KEYBOARDS
# ------------------------------------------------------------------
def admin_dashboard_kb() -> InlineKeyboardMarkup:
    """The central control panel for Binary Monarchs Admins."""
    kb = InlineKeyboardBuilder()
    kb.button(text="📢 New Broadcast", callback_data="adm_start_broadcast")
    kb.button(text="⏳ Pending Requests", callback_data="adm_view_pending") # Logic to be added if needed
    kb.button(text="📊 User Statistics", callback_data="adm_view_stats")
    kb.button(text="🏠 Exit Terminal", callback_data="market_main")
    
    kb.adjust(1) # Stack them vertically for a mobile-friendly menu
    return kb.as_markup()