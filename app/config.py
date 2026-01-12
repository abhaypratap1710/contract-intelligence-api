from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Application configuration."""
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    log_level: str = "INFO"
    
    # Google Gemini Configuration
    gemini_api_key: str = ""
    
    # Storage paths
    data_dir: Path = Path("data")
    upload_dir: Path = Path("data/uploads")
    db_path: Path = Path("data/contracts.db")
    chroma_path: Path = Path("data/chroma")
    
    # Webhook Configuration
    webhook_timeout: int = 10
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Ensure directories exist
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.upload_dir.mkdir(parents=True, exist_ok=True)


settings = Settings()
