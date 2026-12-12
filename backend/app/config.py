"""
SentinelAI - Backend Application Configuration
Loads environment variables and sets defaults for security, database, and inference.
"""

import os
from pydantic import BaseModel

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

class Settings(BaseModel):
    PROJECT_NAME: str = "SentinelAI"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"

    # Security & JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY", "sentinel_ai_super_secret_jwt_key_2026_soc")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 # 24 hours

    # Database: Default MySQL, with transparent SQLite fallback
    MYSQL_USER: str = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD: str = os.getenv("MYSQL_PASSWORD", "")
    MYSQL_HOST: str = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_PORT: int = int(os.getenv("MYSQL_PORT", 3306))
    MYSQL_DB: str = os.getenv("MYSQL_DB", "sentinel_ai")

    # Primary Model Selection
    DEFAULT_MODEL: str = os.getenv("DEFAULT_MODEL", "xgboost")

    # Paths
    BASE_DIR: str = BASE_DIR
    SAVED_MODELS_DIR: str = os.path.join(BASE_DIR, "ml", "saved_models")
    DATASET_DIR: str = os.path.join(BASE_DIR, "ml", "dataset")
    LOGS_DIR: str = os.path.join(BASE_DIR, "logs")

settings = Settings()
