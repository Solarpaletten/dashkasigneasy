"""
DASHKA SIGN EASY - Configuration
Pydantic Settings for environment-based configuration
"""

from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ============ APP ============
    APP_NAME: str = "DASHKA SIGN EASY"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"  # development | staging | production
    API_PREFIX: str = "/api/v1"

    # ============ SECURITY ============
    SECRET_KEY: str = "CHANGE-ME-IN-PRODUCTION-USE-SECRETS-MANAGER"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ============ DATABASE ============
    # PostgreSQL connection string
    # Format: postgresql+asyncpg://user:password@host:port/dbname
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/dashka_sign"
    
    # Connection pool settings
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10
    DB_POOL_RECYCLE: int = 3600

    # ============ REDIS ============
    REDIS_URL: str = "redis://localhost:6379/0"

    # ============ STORAGE (S3 Compatible - Cloudflare R2) ============
    S3_ENDPOINT: str = ""
    S3_ACCESS_KEY: str = ""
    S3_SECRET_KEY: str = ""
    S3_REGION: str = "auto"
    S3_BUCKET_DOCUMENTS: str = "dashka-documents"
    S3_BUCKET_SIGNATURES: str = "dashka-signatures"

    # ============ CRYPTO / SIGNING ============
    # Path to server signing certificate (PEM)
    SIGNING_CERT_PATH: str = "./certs/server.crt"
    # Path to server signing private key (PEM)
    SIGNING_KEY_PATH: str = "./certs/server.key"
    # Password for private key (if encrypted)
    SIGNING_KEY_PASSWORD: str = ""
    # Path to CA certificate for chain validation
    CA_CERT_PATH: Optional[str] = "./certs/ca.crt"

    # ============ STRIPE ============
    STRIPE_SECRET_KEY: str = ""
    STRIPE_WEBHOOK_SECRET: str = ""
    STRIPE_PRICE_STANDARD: str = ""  # price_xxx for 5€ plan
    STRIPE_PRICE_BUSINESS: str = ""  # price_xxx for 15€ plan

    # ============ OAUTH ============
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = "http://localhost:3000/auth/callback/google"

    # ============ EMAIL (Resend) ============
    RESEND_API_KEY: str = ""
    EMAIL_FROM: str = "noreply@dashkasign.eu"

    # ============ CORS ============
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "https://app.dashkasign.eu",
    ]

    # ============ RATE LIMITING ============
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60  # seconds

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.ENVIRONMENT == "production"

    @property
    def database_url_sync(self) -> str:
        """Get synchronous database URL for Alembic migrations."""
        return self.DATABASE_URL.replace("+asyncpg", "")


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Export singleton
settings = get_settings()
