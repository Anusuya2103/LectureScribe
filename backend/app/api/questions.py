"""TH-LectureRAG pedagogical asset route helpers."""

from fastapi import APIRouter, Query

from ..rag.generator import PedagogicalAssetGenerator

router = APIRouter(prefix="/api/rag", tags=["TH-LectureRAG"])
generator = PedagogicalAssetGenerator()


@router.post("/questions")
async def generate_questions(context: str, num_questions: int = Query(5, ge=1, le=20)):
    """Generate Bloom-stratified, Pydantic-validated MCQs."""
    chunks = [{"text": context, "start_time": 0.0, "end_time": 0.0, "speaker_id": "Unknown"}]
    mcqs = generator.generate_mcqs(chunks, num_questions=num_questions)
    return {"status": "success", "questions": [mcq.model_dump() for mcq in mcqs]}
