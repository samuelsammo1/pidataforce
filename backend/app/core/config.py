
"""Application configuration."""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load the backend .env file regardless of the current working directory.
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE)


class Settings:
    """Application settings loaded from environment variables."""

    PROJECT_NAME: str = "PiDataForce"
    API_V1_STR: str = "/api/v1"

    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:postgres@localhost:5432/pidataforce"
    )
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me-in-production")

    # Pi Network settings
    PI_APP_ID: str = os.getenv("PI_APP_ID", "6b0c8250ea735bb5a10b4f00")
    PI_NETWORK_API_KEY: Optional[str] = os.getenv("PI_NETWORK_API_KEY")

    # Frontend settings
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173")


settings = Settings()
