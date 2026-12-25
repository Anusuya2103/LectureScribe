"""Semantic-acoustic discourse segmentation for TH-LectureRAG."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Mapping, Sequence

import numpy as np


@dataclass(frozen=True)
class DiscourseChunk:
    """A dynamically identified lecture discourse segment."""

    chunk_id: str
    start_time: float
    end_time: float
    speaker_id: str
    text: str
    embedding: np.ndarray = field(compare=False, repr=False)


class DynamicDiscourseSegmenter:
    """Detect semantic and speaker-turn boundaries in timestamped sentences."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2", alpha: float = 0.75) -> None:
        self.alpha = alpha
        self.model_name = model_name
        self._model = None

    def _get_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
        return self._model

    @staticmethod
    def _as_float(value: object, default: float = 0.0) -> float:
        try:
            return float(value if value is not None else default)
        except (TypeError, ValueError):
            return default

    def segment(self, sentences: Sequence[Mapping[str, object]] | Iterable[Mapping[str, object]], lecture_id: str = "lecture") -> list[DiscourseChunk]:
        """Segment sentences and return one or more :class:`DiscourseChunk` objects."""
        rows = [dict(row) for row in sentences if isinstance(row, Mapping)]
        if not rows:
            return []

        texts = [str(row.get("text", row.get("sentence", ""))).strip() for row in rows]
        texts = [text for text in texts if text]
        if not texts:
            return []

        try:
            embeddings = np.asarray(self._get_model().encode(texts, normalize_embeddings=True), dtype=np.float32)
        except Exception:
            # Deterministic hash fallback keeps the subsystem usable in offline/lightweight deployments.
            embeddings = np.asarray([[float(sum(ord(c) * (i + 1) for i, c in enumerate(text)) % 997) for text in texts] for _ in range(1)], dtype=np.float32)
            embeddings = np.zeros((len(texts), 16), dtype=np.float32)
            for i, text in enumerate(texts):
                for j, value in enumerate(text.encode("utf-8")[:16]):
                    embeddings[i, j] = value
            norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
            embeddings = np.divide(embeddings, np.where(norms == 0, 1.0, norms))

        if embeddings.ndim == 1:
            embeddings = embeddings.reshape(1, -1)

        boundary_indexes: set[int] = set()
        if len(embeddings) >= 5:
            scores: list[float] = []
            for i in range(2, len(embeddings) - 2):
                left = embeddings[i - 2:i].sum(axis=0)
                right = embeddings[i:i + 2].sum(axis=0)
                denom = float(np.linalg.norm(left) * np.linalg.norm(right))
                scores.append(float(left @ right / denom) if denom else 0.0)
            if scores:
                mu = float(np.mean(scores))
                sigma = float(np.std(scores))
                threshold = mu - self.alpha * sigma
                for i, score in enumerate(scores, start=2):
                    if score < threshold:
                        boundary_indexes.add(i)

        for i, row in enumerate(rows):
            if i > 0:
                previous = str(rows[i - 1].get("speaker", rows[i - 1].get("speaker_id", "Unknown")))
                current = str(row.get("speaker", row.get("speaker_id", "Unknown")))
                if previous != current:
                    boundary_indexes.add(i)

        boundaries = sorted({0, len(rows), *boundary_indexes})
        chunks: list[DiscourseChunk] = []
        for chunk_number, (start, end) in enumerate(zip(boundaries, boundaries[1:])):
            if start >= end:
                continue
            chunk_rows = rows[start:end]
            chunk_text = " ".join(str(row.get("text", row.get("sentence", ""))).strip() for row in chunk_rows if str(row.get("text", row.get("sentence", ""))).strip())
            if not chunk_text:
                continue
            chunk_embedding = embeddings[start:end].mean(axis=0)
            norm = float(np.linalg.norm(chunk_embedding))
            if norm:
                chunk_embedding = chunk_embedding / norm
            first = chunk_rows[0]
            chunks.append(DiscourseChunk(
                chunk_id=f"{lecture_id}_chunk_{chunk_number:04d}",
                start_time=self._as_float(first.get("start", first.get("start_time", 0.0))),
                end_time=self._as_float(chunk_rows[-1].get("end", chunk_rows[-1].get("end_time", 0.0))),
                speaker_id=str(first.get("speaker", first.get("speaker_id", "Unknown"))),
                text=chunk_text,
                embedding=chunk_embedding.astype(np.float32),
            ))
        return chunks
