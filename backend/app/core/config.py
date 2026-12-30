import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    HOST: str = "0.0.0.0"
    PORT: int = 8000
    ENVIRONMENT: str = "development"
    BASE_URL: str = "http://localhost:8000"

    # AI Model Configuration (CPU Only, 16GB RAM)
    WHISPER_MODEL_NAME: str = "large-v3-turbo"
    DEVICE: str = "cpu"
    COMPUTE_TYPE: str = "int8"
    CPU_THREADS: int = 4
    EMBEDDING_MODEL_NAME: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

    # HF Token (Optional)
    HF_TOKEN: Optional[str] = None

    # Cloud LLM Providers (Claude first, then free-tier fallbacks)
    CLAUDE_API_KEY: Optional[str] = None
    GROQ_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    LLM_PROVIDER: str = "claude"
    CLAUDE_MODEL: str = "claude-sonnet-5-5"
    GROQ_MODEL: str = "openai/gpt-oss-120b"
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # Email
    RESEND_API_KEY: Optional[str] = None
    EMAIL_FROM: str = "Meeting Intelligence <onboarding@resend.dev>"
    SMTP_SERVER: Optional[str] = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_USE_TLS: bool = True

    # Auth: JWT bearer tokens
    # IMPORTANT: override JWT_SECRET in .env for any public deployment.
    JWT_SECRET: str = "change-me-in-production-please"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # Storage & DB
    DATABASE_URL: str = "sqlite:///./meeting_intelligence.db"
    MAX_UPLOAD_BYTES: int = 100 * 1024 * 1024
    STORAGE_DIR: str = "./uploads"
    PDF_STORAGE_DIR: str = "./generated_pdfs"

settings = Settings()

# Ensure directories exist
os.makedirs(settings.STORAGE_DIR, exist_ok=True)
os.makedirs(settings.PDF_STORAGE_DIR, exist_ok=True)
