"""
Configuration using pydantic-settings.

WHY: Environment-based config prevents hardcoding secrets.
IMPACT: 
- Security: No secrets in git
- Flexibility: Different configs for dev/staging/prod
- Validation: Pydantic validates at startup (fail-fast)
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Literal

class Settings(BaseSettings):
    # App Config
    APP_NAME: str = "User Service"
    ENVIRONMENT: Literal["dev", "staging", "prod"] = "dev"
    DEBUG: bool = False
    
    # MongoDB
    # WHY: Connection string instead of separate host/port/db
    # IMPACT: Easier to deploy (one env var instead of 3)
    MONGO_URL: str = Field(..., description="MongoDB connection string")
    MONGO_DB_NAME: str = "user_db"
    
    # WHY: Connection pooling parameters
    # IMPACT: 
    # - min_pool_size: Pre-allocate connections (reduces latency on first request)
    # - max_pool_size: Prevent MongoDB from being overwhelmed under load
    MONGO_MIN_POOL_SIZE: int = 10
    MONGO_MAX_POOL_SIZE: int = 100
    
    # JWT Security
    # WHY: Separate secret key for JWT signing
    # IMPACT: If compromised, only JWTs are affected (not DB passwords)
    SECRET_KEY: str = Field(..., min_length=32, description="JWT secret key")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Redis (for rate limiting)
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Observability
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )

# Singleton instance
# WHY: Load config once at startup, not on every request
# IMPACT: Performance (no repeated file reads)
settings = Settings()
