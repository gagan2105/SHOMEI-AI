"""SHOMEI AI - Core Configuration"""

from functools import lru_cache
from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # =========================================================================
    # Application
    # =========================================================================
    APP_NAME: str = "SHOMEI AI"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = Field(..., min_length=32)
    API_PREFIX: str = "/api/v1"

    # =========================================================================
    # Database
    # =========================================================================
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/shomei"
    DATABASE_URL_SYNC: str = "postgresql://postgres:postgres@localhost:5432/shomei"
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10

    # =========================================================================
    # Redis
    # =========================================================================
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_PASSWORD: Optional[str] = None

    # =========================================================================
    # Celery
    # =========================================================================
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # =========================================================================
    # Authentication & Security
    # =========================================================================
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_EXPIRE_DAYS: int = 7
    BCRYPT_ROUNDS: int = 12
    ACCESS_TOKEN_COOKIE_NAME: str = "shomei_access_token"
    REFRESH_TOKEN_COOKIE_NAME: str = "shomei_refresh_token"

    # =========================================================================
    # CORS
    # =========================================================================
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]
    CORS_ALLOW_CREDENTIALS: bool = True

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | List[str]) -> List[str]:
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    # =========================================================================
    # File Storage (S3-compatible)
    # =========================================================================
    STORAGE_ENDPOINT: str = "http://localhost:9000"
    STORAGE_ACCESS_KEY: str = "minioadmin"
    STORAGE_SECRET_KEY: str = "minioadmin"
    STORAGE_BUCKET: str = "shomei-documents"
    STORAGE_REGION: str = "us-east-1"
    STORAGE_PUBLIC_URL: str = "http://localhost:9000/shomei-documents"

    # =========================================================================
    # AI / LLM Providers
    # =========================================================================
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-1.5-pro"
    GEMINI_TEMPERATURE: float = 0.1
    GEMINI_MAX_TOKENS: int = 8192

    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None

    # =========================================================================
    # OCR
    # =========================================================================
    OCR_ENGINE: str = "paddleocr"
    PADDLE_OCR_LANG: str = "en"
    PADDLE_OCR_USE_GPU: bool = False

    # =========================================================================
    # SLM (Small Language Model)
    # =========================================================================
    SLM_BASE_MODEL: str = "microsoft/phi-3-mini-4k-instruct"
    SLM_DEVICE: str = "cpu"
    SLM_QUANTIZATION: str = "4bit"
    SLM_LORA_R: int = 16
    SLM_LORA_ALPHA: int = 32
    SLM_LORA_DROPOUT: float = 0.1

    # =========================================================================
    # Blockchain
    # =========================================================================
    BLOCKCHAIN_ENABLED: bool = False
    BLOCKCHAIN_RPC_URL: str = "http://localhost:8545"
    BLOCKCHAIN_CHAIN_ID: int = 31337
    BLOCKCHAIN_PRIVATE_KEY: Optional[str] = None
    BLOCKCHAIN_CONTRACT_ADDRESS: Optional[str] = None
    BLOCKCHAIN_GAS_LIMIT: int = 5000000
    BLOCKCHAIN_GAS_PRICE: int = 20000000000

    # =========================================================================
    # Email
    # =========================================================================
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM: str = "noreply@shomei.ai"

    # =========================================================================
    # Rate Limiting
    # =========================================================================
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW_SECONDS: int = 60

    # =========================================================================
    # Logging
    # =========================================================================
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    # =========================================================================
    # Computed Properties
    # =========================================================================
    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT.lower() == "development"

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.lower() == "production"

    @property
    def database_url_async(self) -> str:
        return self.DATABASE_URL

    @property
    def database_url_sync(self) -> str:
        return self.DATABASE_URL_SYNC


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()