import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    """
    Binary Monarchs Engine Configuration
    Validates all secrets from .env on startup.
    """
    # Telegram
    BOT_TOKEN: str
    ADMIN_ID: int
    BOT_USERNAME: str
    APP_LINK: str

    # Deriv
    DERIV_ID: str
    DERIV_TOKEN: str

    # Database
    # Defaulting to async sqlite if not specified
    DB_URL: str = Field(default="sqlite+aiosqlite:///./terminal.db")

    # Security
    LOCK_KEY: str
    JWT_KEY: str
    SECRET_SALT: str

    # Rewards
    GIFT_AMOUNT: int = Field(default=100)
    REF_LEVEL_1: int = Field(default=500)
    REF_LEVEL_2: int = Field(default=100)

    # Mini App Settings
    MINI_APP_URL: str
    MODE: str = "dev"

    # Configuration for Pydantic to find the .env file
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore" # Skips extra variables if they exist
    )

# Create the settings object to be imported elsewhere
settings = Settings()

# Simple confirmation for terminal
if settings.MODE == "dev":
    print(f"🛠️ Monarch Config Loaded in {settings.MODE.upper()} mode.")