import os
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()


class Settings:
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "Galaxy One")
    VERSION: str = os.getenv("VERSION", "1.0.0")

    # DO NOT hardcode your real secret here! Pull it from .env with a safe local fallback.
    SECRET_KEY: str = os.getenv("SECRET_KEY", "insecure-dev-fallback-key")

    # Fetch raw database URL
    _db_url: str = os.getenv("DATABASE_URL", "sqlite:///./reputation.db")

    # 1. Fix Render's legacy 'postgres://' prefix for SQLAlchemy compatibility
    # 2. Convert 'sslmode' query params if using Neon or Supabase
    DATABASE_URL: str = _db_url.replace("postgres://", "postgresql://", 1)

    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")

    # Cast to int safely with a fallback
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))


settings = Settings()