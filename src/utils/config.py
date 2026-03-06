"""Configuration settings."""
import os
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Application settings."""

    app_name: str = "Casino Analytics Platform"
    app_version: str = "1.0.0"
    debug: bool = True

    # Database
    database_url: str = "sqlite:///./casino_analytics.db"
    snowflake_account: str = os.getenv("SNOWFLAKE_ACCOUNT", "")
    snowflake_user: str = os.getenv("SNOWFLAKE_USER", "")
    snowflake_password: str = os.getenv("SNOWFLAKE_PASSWORD", "")
    snowflake_database: str = "CASINO_ANALYTICS"
    snowflake_schema: str = "PUBLIC"

    # Analytics
    churn_threshold: float = 0.7
    engagement_window_days: int = 30
    min_bets_for_analysis: int = 10

    @property
    def base_dir(self) -> Path:
        return Path(__file__).parent.parent.parent


settings = Settings()
