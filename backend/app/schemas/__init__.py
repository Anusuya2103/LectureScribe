"""
Pydantic schemas for request/response validation.
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, field_validator

# ---------- Request Schemas ----------

class TranscriptionRequest(BaseModel):
    file_path: str = Field(..., min_length=1, max_length=1000, description="Path to uploaded audio file")
    language: str = Field("auto", description="Language code (en, ta, auto)")
    task: str = Field("transcribe", description="transcribe or translate")
    word_timestamps: bool = Field(True, description="Include word timestamps")

    @field_validator("language")
    @classmethod
    def validate_language(cls, value: str) -> str:
        if value not in {"auto", "en", "ta"}:
            raise ValueError("language must be auto, en, or ta")
        return value

class SummarizationRequest(BaseModel):
    transcript_path: str = Field(..., min_length=1, max_length=1000)
    max_length: int = Field(500, ge=100, le=1000)
    min_length: int = Field(50, ge=20, le=200)

class DiarizationRequest(BaseModel):
    audio_path: str = Field(..., min_length=1, max_length=1000)
    transcript_path: str = Field(..., min_length=1, max_length=1000)
    num_speakers: Optional[int] = Field(None, ge=1, le=20)

class QuestionGenerationRequest(BaseModel):
    transcript_path: str = Field(..., min_length=1, max_length=1000)
    num_questions: int = Field(5, ge=1, le=20)
    question_types: List[str] = Field(["short_answer", "mcq"])

# ---------- Response Schemas ----------

class UploadResponse(BaseModel):
    message: str
    file_id: str
    filename: str
    path: str
    size: int
    content_type: str

class TranscriptionResponse(BaseModel):
    status: str
    transcript: str
    segments: List[Dict[str, Any]]
    language: Optional[str] = None
    saved_to: str
    duration: Optional[float] = None

class SummaryResponse(BaseModel):
    status: str
    summary: str
    structured: Optional[Dict[str, Any]] = None
    saved_to: str

class DiarizationResponse(BaseModel):
    status: str
    labeled_transcript: str
    speakers: List[str]
    saved_to: str

class QuestionResponse(BaseModel):
    status: str
    questions: List[Dict[str, Any]]
    saved_to: Optional[str] = None

class StatusResponse(BaseModel):
    status: str
    progress: int
    message: Optional[str] = None
    result: Optional[Dict[str, Any]] = None