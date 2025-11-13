from pydantic_settings import BaseSettings
from typing import List, Optional
import json

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://avnadmin:AVNS_W5hwUrg273IWQquF4J7@pg-19ca8e4a-petergatitu61-111d.e.aivencloud.com:14741/ev?ssl=require"
    
    # Security
    SECRET_KEY: str = "325a70a235eb0d2aad61314ff64d9be5efd57f9191da60871c921827c2c131cc"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    
    # AI/ML
    GROQ_API_KEY: str = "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"
    GROQ_MODEL: str = "meta-llama/llama-4-maverick-17b-128e-instruct"
    
    # External Services
    ALERT_WEBHOOK_URL: Optional[str] = None
    KOBO_API_URL: Optional[str] = None
    KOBO_API_TOKEN: Optional[str] = None
    
    # Application
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    class Config:
        env_file = ".env"

settings = Settings()