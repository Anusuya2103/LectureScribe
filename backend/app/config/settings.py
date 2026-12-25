"""
Application settings with environment variable validation.
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import ConfigDict

class Settings(BaseSettings):
    """Application settings validated from environment variables."""

    # HuggingFace
    huggingface_token: Optional[str] = None
    
    # Database
    database_url: str = "sqlite:///./classroom_minutes.db"
    
    # Models
    whisper_model: str = "base"
    asr_model: str = "large"
    summarization_model: str = "facebook/bart-large-cnn"
    diarization_model: str = "pyannote/speaker-diarization"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    cors_origins: list[str] = [
        "http://localhost:8080",
        "http://127.0.0.1:8080"
    ]
    
    # Allowed MIME types for upload
    allowed_mime_types: list[str] = [
        "audio/mpeg", "audio/mp3", "audio/wav", "audio/x-wav",
        "audio/mp4", "audio/aac", "audio/ogg", "audio/flac",
        "audio/x-ms-wma", "audio/aiff", "application/octet-stream",
    ]
    allowed_audio_extensions: list[str] = [
        ".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac", ".aiff",
    ]
    max_file_size: int = 500 * 1024 * 1024  # 500 MB
    
    # Directories
    upload_dir: str = "./data/raw"
    transcript_dir: str = "./data/transcripts"
    summary_dir: str = "./data/summaries"
    temp_dir: str = "./data/temp"
    export_dir: str = "./exports"
    
    # Logging
    log_level: str = "INFO"
    
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

settings = Settings()
