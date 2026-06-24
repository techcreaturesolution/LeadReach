from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ── App ───────────────────────────────────────────────
    APP_NAME: str = "LeadReach AI"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    API_V1_PREFIX: str = "/api/v1"

    # ── Database ──────────────────────────────────────────
    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/leadreach"
    DATABASE_URL_SYNC: str = "postgresql://postgres:password@localhost:5432/leadreach"

    # ── Auth / JWT ────────────────────────────────────────
    SECRET_KEY: str = "change-me-to-a-random-string"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # ── Google OAuth ──────────────────────────────────────
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = "http://localhost:3000/api/auth/callback/google"

    # ── OpenRouter ────────────────────────────────────────
    OPENROUTER_API_KEY: str = ""
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"

    # ── Redis / Celery ────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"

    # ── Google Business API ───────────────────────────────
    GOOGLE_BUSINESS_API_KEY: str = ""
    GOOGLE_BUSINESS_API_URL: str = ""

    # ── Email Sending ─────────────────────────────────────
    DEFAULT_SMTP_HOST: str = ""
    DEFAULT_SMTP_PORT: int = 587
    DEFAULT_SMTP_USER: str = ""
    DEFAULT_SMTP_PASSWORD: str = ""

    # ── Frontend ──────────────────────────────────────────
    FRONTEND_URL: str = "http://localhost:3000"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
