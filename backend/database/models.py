import random
import string
from datetime import datetime
from typing import List, Optional

from sqlalchemy import BigInteger, String, Float, DateTime, Integer, ForeignKey, Boolean, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.ext.asyncio import AsyncAttrs

def generate_monarch_id():
    """Generates a unique ID like BM-A1B2."""
    code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"BM-{code}"

class Base(AsyncAttrs, DeclarativeBase):
    pass

# ------------------------------------------------------------------
# 1. CORE USER & REFERRAL SYSTEM
# ------------------------------------------------------------------
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    monarch_id: Mapped[str] = mapped_column(String(10), default=generate_monarch_id, unique=True)
    username: Mapped[Optional[str]] = mapped_column(String(100))
    language: Mapped[str] = mapped_column(String(5), default="en")
    
    # Security: Encrypted Deriv Token (Store as ciphertext)
    encrypted_deriv_token: Mapped[Optional[str]] = mapped_column(Text)
    
    # Wallet System
    bmx_balance: Mapped[float] = mapped_column(Float, default=100.0)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Referral System
    referred_by: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    referrals: Mapped[List["User"]] = relationship("User", back_populates="referrer", cascade="all, delete-orphan")
    referrer: Mapped[Optional["User"]] = relationship("User", back_populates="referrals", remote_side=[id])

    # Connect to Bot Access & Pool Contributions
    unlocked_bots: Mapped[List["UserBotAccess"]] = relationship(back_populates="user")
    contributions: Mapped[List["PoolContribution"]] = relationship(back_populates="user")

# ------------------------------------------------------------------
# 2. BOT MARKETPLACE (FREE & PREMIUM)
# ------------------------------------------------------------------
class BotStrategy(Base):
    __tablename__ = "bot_strategies"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    description: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(30)) # e.g., "Volatility", "Crash/Boom"
    
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False)
    price_bmx: Mapped[float] = mapped_column(Float, default=0.0)
    
    file_path: Mapped[str] = mapped_column(String(200)) # Path to assets/bots/xml_file
    win_rate_display: Mapped[str] = mapped_column(String(10), default="75%")

    # Relationships
    access_records: Mapped[List["UserBotAccess"]] = relationship(back_populates="bot")
    target_pools: Mapped[List["Pool"]] = relationship(back_populates="target_bot")

# ------------------------------------------------------------------
# 3. CROWDFUNDING & ECONOMY
# ------------------------------------------------------------------
class Pool(Base):
    __tablename__ = "crowdfund_pools"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text)
    
    goal_bmx: Mapped[float] = mapped_column(Float)
    current_funding: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[str] = mapped_column(String(20), default="active") # active, reached, closed
    
    target_bot_id: Mapped[int] = mapped_column(Integer, ForeignKey("bot_strategies.id"))
    target_bot: Mapped["BotStrategy"] = relationship(back_populates="target_pools")

    # Tracking who contributed
    contributions: Mapped[List["PoolContribution"]] = relationship(back_populates="pool")

class PoolContribution(Base):
    """Tracks how much a specific user contributed to a specific pool."""
    __tablename__ = "pool_contributions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    pool_id: Mapped[int] = mapped_column(Integer, ForeignKey("crowdfund_pools.id"))
    amount_bmx: Mapped[float] = mapped_column(Float)
    contributed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["User"] = relationship(back_populates="contributions")
    pool: Mapped["Pool"] = relationship(back_populates="contributions")

# ------------------------------------------------------------------
# 4. JUNCTION TABLES (ACCESS TRACKING)
# ------------------------------------------------------------------
class UserBotAccess(Base):
    """Tracks which users have unlocked which premium bots."""
    __tablename__ = "user_bot_access"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    bot_id: Mapped[int] = mapped_column(Integer, ForeignKey("bot_strategies.id"))
    unlocked_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["User"] = relationship(back_populates="unlocked_bots")
    bot: Mapped["BotStrategy"] = relationship(back_populates="access_records")