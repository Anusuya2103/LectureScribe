"""TH-LectureRAG chat route helpers."""

from typing import Mapping, Sequence

from fastapi import APIRouter

from ..rag.segmenter import DynamicDiscourseSegmenter
from ..rag.graph_builder import TemporalGraphIndexer
from ..rag.retriever import HybridTHRetriever

router = APIRouter(prefix="/api/rag", tags=["TH-LectureRAG"])


@router.post("/chat")
async def chat(question: str, transcript_id: str = "default",
               segments: Sequence[Mapping[str, object]] = ()):
    """Retrieve grounded context for a chat query using hybrid TH retrieval."""
    segmenter = DynamicDiscourseSegmenter()
    chunks = segmenter.segment(segments, lecture_id=transcript_id)
    graph = TemporalGraphIndexer(transcript_id)
    if chunks:
        graph.build(chunks)
    retriever = HybridTHRetriever(graph_indexer=graph if chunks else None)
    retriever.index(chunks)
    ranked = retriever.retrieve(question, top_k=5)
    return {"status": "success", "question": question,
            "answer": " ".join(item["text"] for item in ranked[:3]), "sources": ranked}
