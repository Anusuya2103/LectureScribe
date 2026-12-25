"""Temporal-Hierarchical Lecture RAG subsystem."""

from .segmenter import DiscourseChunk, DynamicDiscourseSegmenter
from .graph_builder import TemporalGraphIndexer
from .retriever import HybridTHRetriever
from .generator import Flashcard, MCQ, PedagogicalAssetGenerator

__all__ = [
    "DiscourseChunk", "DynamicDiscourseSegmenter", "TemporalGraphIndexer",
    "HybridTHRetriever", "Flashcard", "MCQ", "PedagogicalAssetGenerator",
]
