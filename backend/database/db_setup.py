import asyncio
import sys
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from backend.config import settings
from backend.database.models import Base

# Create Async Engine
# settings.DB_URL should look like "sqlite+aiosqlite:///./terminal.db" 
# or "postgresql+asyncpg://user:pass@localhost/dbname"
engine = create_async_engine(
    settings.DB_URL,
    echo=True,  # Useful for debugging SQL queries in the terminal
)

# Factory for creating database sessions
async_session = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def init_db():
    """
    DEV MODE ONLY: Wipes and recreates the database.
    """
    print("\n" + "="*30)
    print("🔄 INITIALIZING MONARCH DATABASE")
    print("="*30)
    
    async with engine.begin() as conn:
        # 1. Drop everything
        print("🗑️  Dropping old tables...")
        await conn.run_sync(Base.metadata.drop_all)
        
        # 2. Create everything new
        print("🏗️  Creating Master Blueprint tables...")
        await conn.run_sync(Base.metadata.create_all)
        
    print("✅ Database tables created successfully.")
    
    # 3. Optional: Add Initial Data (Seeding)
    # You can call a seed_data() function here to populate initial Bot Strategies
    
    print("\n👑 MONARCH SYSTEM: Ready and Clean.")
    print("="*30 + "\n")

if __name__ == "__main__":
    # Safety Check: Prevent accidental wipe in production
    if "--force" not in sys.argv:
        confirm = input("⚠️  This will WIPE all data. Continue? (y/n): ")
        if confirm.lower() != 'y':
            print("❌ Setup aborted.")
            sys.exit()

    try:
        asyncio.run(init_db())
    except Exception as e:
        print(f"❌ Error during DB setup: {e}")