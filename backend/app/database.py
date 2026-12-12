"""
SentinelAI - Database Connection & Session Management
Supports MySQL persistence with transparent SQLite fallback for resilient development.
"""

import os
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.models.models import Base
from backend.app.config import settings

logger = logging.getLogger("SentinelAI.Database")

def get_engine():
    # Build MySQL URI
    pw = f":{settings.MYSQL_PASSWORD}" if settings.MYSQL_PASSWORD else ""
    mysql_uri = f"mysql+pymysql://{settings.MYSQL_USER}{pw}@{settings.MYSQL_HOST}:{settings.MYSQL_PORT}/{settings.MYSQL_DB}?charset=utf8mb4"

    try:
        engine = create_engine(mysql_uri, pool_pre_ping=True, pool_recycle=3600)
        with engine.connect() as conn:
            pass
        logger.info(f"Connected successfully to MySQL at {settings.MYSQL_HOST}:{settings.MYSQL_PORT}/{settings.MYSQL_DB}")
        return engine, "MySQL"
    except Exception as e:
        # Fallback to local SQLite database
        db_dir = os.path.join(settings.BASE_DIR, "backend", "data")
        os.makedirs(db_dir, exist_ok=True)
        sqlite_path = os.path.join(db_dir, "sentinel_ai.db")
        sqlite_uri = f"sqlite:///{sqlite_path}"
        logger.warning(f"MySQL connection unavailable ({e}). Using persistent SQLite fallback at {sqlite_path}")
        engine = create_engine(sqlite_uri, connect_args={"check_same_thread": False})
        return engine, "SQLite"

engine, DB_DIALECT = get_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initializes tables in database."""
    Base.metadata.create_all(bind=engine)
    logger.info(f"Database schema initialized using {DB_DIALECT} dialect.")

# Ensure tables exist immediately
init_db()

def get_db():
    """FastAPI dependency for database sessions."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
