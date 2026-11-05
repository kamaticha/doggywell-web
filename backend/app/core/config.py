"""Application configuration (loads from .env)."""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # LINE
    LINE_CHANNEL_ACCESS_TOKEN: str = ""
    LINE_CHANNEL_SECRET: str = ""

    # LIFF
    LIFF_ID_PROFILE: str = ""
    LIFF_ID_ASSESSMENT: str = ""
    LIFF_ID_HISTORY: str = ""
    LIFF_ID_KB: str = ""
    LIFF_ID_FINDVET: str = ""

    # DB
    DATABASE_URL: str = "sqlite:///./doggywell.db"

    # Google Maps
    GOOGLE_MAPS_API_KEY: str = ""

    # App
    APP_ENV: str = "development"
    APP_SECRET: str = "change-me"
    BASE_URL: str = "http://localhost:8000"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
