from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

# Explicitly load .env file
load_dotenv()

class Settings(BaseSettings):
    # LLM API Keys
    GOOGLE_API_KEY: str = ""
    GROQ_API_KEY: str = ""
    
    # App Settings
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    
    # Security / Rate Limiting
    STREAMLIT_SECRET_KEY: str = "default_unsafe_key_for_dev_only"
    MAX_REQUESTS_PER_MINUTE: int = 60
    
    # Database
    DATABASE_URL: str = "sqlite:///business_data.db"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
