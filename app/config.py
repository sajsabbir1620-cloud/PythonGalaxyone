import os
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()


class Settings:
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "Galaxy One")
    VERSION: str = os.getenv("VERSION", "1.0.0")

    # DO NOT hardcode your real secret here! Pull it from .env with a safe local fallback.
    SECRET_KEY: str = os.getenv("SECRET_KEY", "insecure-dev-fallback-key")

    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./reputation.db")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))


settings = Settings()