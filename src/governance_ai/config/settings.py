"""
Configuration settings for the Governance AI Agent Platform.
"""
from pydantic_settings import BaseSettings
from typing import Optional, List
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "Governance AI Agent Platform"
    app_version: str = "0.1.0"
    debug: bool = False
    
    # API Settings
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # LLM Configuration
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4-turbo-preview"
    llm_temperature: float = 0.7
    max_tokens: int = 4096
    
    # Document Processing
    max_file_size_mb: int = 50
    supported_extensions: List[str] = [".pdf", ".docx", ".txt", ".md", ".xlsx"]
    
    # Stage Gate Configuration
    stage_gates: List[str] = [
        "Initiation",
        "Planning", 
        "Execution",
        "Monitoring",
        "Closure"
    ]
    
    # Risk Management
    risk_threshold_low: float = 0.3
    risk_threshold_medium: float = 0.6
    risk_threshold_high: float = 0.8
    
    # Database (optional)
    database_url: Optional[str] = None
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
