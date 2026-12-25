"""Dual-path hybrid temporal-hierarchical retrieval."""

from __future__ import annotations

from typing import Iterable, Sequence

import numpy as np

from .graph_builder import TemporalGraphIndexer
from .segmenter import DiscourseChunk


class HybridTHRetriever:
    """Rank discourse chunks using dense, sparse, and graph-distance signals."""

    def __init__(self, graph_indexer: TemporalGraphIndexer | None = None, model_name: str = "all-MiniLM-L6-v2",
                 lambda_dense: float = 0.5, lambda_sparse: float = 0.3, lambda_graph: float = 0.2) -> None:
        self.graph_indexer = graph_indexer
        self.model_name = model_name
        self.lambda_dense = lambda_dense
        self.lambda_sparse = lambda_sparse
        self.lambda_graph = lambda_graph
        self.chunks: list[DiscourseChunk] = []
        self._bm25 = None
        self._model = None

    def _get_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
        return self._model

    @staticmethod
    def _cosine(left: np.ndarray, right: np.ndarray) -> float:
        left = np.asarray(left, dtype=np.float32).reshape(-1)
        right = np.asarray(right, dtype=np.float32).reshape(-1)
        denom = float(np.linalg.norm(left) * np.linalg.norm(right))
        return float(left @ right / denom) if denom else 0.0

    @staticmethod
    def _minmax(values: np.ndarray) -> np.ndarray:
        if len(values) == 0:
            return values
        low, high = float(values.min()), float(values.max())
        if high == low:
            return np.zeros_like(values, dtype=np.float32)
        return (values - low) / (high - low)

    def index(self, chunks: Sequence[DiscourseChunk]) -> None:
        """Initialize sparse retrieval and cache chunks for this lecture."""
        self.chunks = list(chunks)
        try:
            from rank_bm25 import BM25Okapi

            tokenized = [chunk.text.lower().split() for chunk in chunks]
            self._bm25 = BM25Okapi(tokenized) if tokenized and tokenized[0] else None
        except Exception:
            self._bm25 = None

    def _graph_score(self, query: str, chunk: DiscourseChunk) -> float:
        """Compute inverse graph distance, safely falling back to 0 without a graph."""
        if not self.graph_indexer or not getattr(self.graph_indexer, "initialized", False):
            return 0.0
        target = self.graph_indexer.get_chunk_node(chunk.chunk_id)
        if target not in self.graph_indexer.graph:
            return 0.0

        macro_nodes = [n for n, d in self.graph_indexer.graph.nodes(data=True) if d.get("level") == "macro"]
        best = None
        for macro in macro_nodes:
            try:
                import networkx as nx

                distance = len(nx.shortest_path(self.graph_indexer.graph, macro, target)) - 1
                best = distance if best is None else min(best, distance)
            except Exception:
                continue
        if best is None:
            return 0.0
        return 1.0 / (best + 1.0)

    def retrieve(self, query: str, top_k: int = 5) -> list[dict]:
        """Retrieve and return ranked chunks with text, timestamps, speaker, and scores."""
        if not self.chunks:
            return []

        try:
            query_embedding = np.asarray(self._get_model().encode([query], normalize_embeddings=True)[0], dtype=np.float32)
        except Exception:
            query_embedding = np.zeros(16, dtype=np.float32)

        dense_scores = []
        sparse_scores = []
        graph_scores = []
        for chunk in self.chunks:
            dense_scores.append(self._cosine(query_embedding, chunk.embedding))
            graph_scores.append(self._graph_score(query, chunk))

        if self._bm25 is not None:
            try:
                sparse_scores = list(self._bm25.get_scores(query.lower().split()))
            except Exception:
                sparse_scores = [0.0] * len(self.chunks)
        else:
            query_terms = set(query.lower().split())
            sparse_scores = [sum(term in chunk.text.lower() for term in query_terms) for chunk in self.chunks]

        dense = self._minmax(np.asarray(dense_scores, dtype=np.float32))
        sparse = self._minmax(np.asarray(sparse_scores, dtype=np.float32))
        graph = np.asarray(graph_scores, dtype=np.float32)
        combined = self.lambda_dense * dense + self.lambda_sparse * sparse + self.lambda_graph * graph

        ranked = sorted(range(len(self.chunks)), key=lambda i: combined[i], reverse=True)
        results: list[dict] = []
        for rank, i in enumerate(ranked[:max(1, top_k)], start=1):
            chunk = self.chunks[i]
            results.append({
                "rank": rank,
                "chunk_id": chunk.chunk_id,
                "text": chunk.text,
                "start_time": chunk.start_time,
                "end_time": chunk.end_time,
                "speaker_id": chunk.speaker_id,
                "speaker_role": chunk.speaker_id,
                "dense_score": float(dense[i]),
                "sparse_score": float(sparse[i]),
                "graph_score": float(graph[i]),
                "score": float(combined[i]),
            })
        return results
