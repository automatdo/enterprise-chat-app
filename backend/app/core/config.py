from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # API Keys
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    perplexity_api_key: Optional[str] = os.getenv("PERPLEXITY_API_KEY")
    together_api_key: Optional[str] = os.getenv("TOGETHER_API_KEY")
    
    # Database
    database_url: str = "sqlite:///./chat_app.db"
    
    # Security
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Upload settings
    max_file_size: int = 50 * 1024 * 1024  # 50MB
    allowed_file_types: list = [
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "audio/mpeg",
        "audio/wav",
        "audio/x-wav",
        "audio/webm",
        "video/mp4",
        "video/avi",
        "video/mov",
        "video/webm",
        "image/jpeg",
        "image/png",
        "image/gif"
    ]
    
    # LLM Settings
    default_llm_provider: str = "openai"
    max_tokens: int = 4096
    temperature: float = 0.7
    
    # Search settings
    enable_web_search: bool = True
    search_results_limit: int = 5
    
    # App settings
    app_name: str = "Enterprise Chat Application"
    version: str = "1.0.0"
    debug: bool = True
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()