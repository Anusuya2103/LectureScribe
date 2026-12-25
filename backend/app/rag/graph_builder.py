"""Three-layer temporal knowledge graph and vector indexing."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence

import networkx as nx

from .segmenter import DiscourseChunk


class TemporalGraphIndexer:
    """Index lecture chunks as macro/meso/micro graph nodes alongside ChromaDB."""

    def __init__(self, lecture_id: str, persist_directory: str | Path = "./data/chroma_db") -> None:
        self.lecture_id = lecture_id
        self.persist_directory = str(persist_directory)
        self.graph = nx.DiGraph()
        self.initialized = False
        self.collection = None
        self._chroma = None

    def _initialize_chroma(self):
        if self._chroma is not None:
            return
        try:
            import chromadb

            self._chroma = chromadb.PersistentClient(path=self.persist_directory)
            self.collection = self._chroma.get_or_create_collection(
                name=f"lecture_{self.lecture_id}", metadata={"hnsw:space": "cosine"}
            )
        except Exception as exc:
            print(f"Warning: ChromaDB unavailable: {exc}")
            self.collection = None

    @staticmethod
    def _terms(text: str, limit: int = 8) -> list[str]:
        """Extract lightweight technical terms using word frequency/length heuristics."""
        import re

        words = re.findall(r"[A-Za-z][A-Za-z0-9_-]{3,}", text.lower())
        counts = Counter(words)
        return [word for word, _ in counts.most_common(limit)]

    def build(self, chunks: Sequence[DiscourseChunk], topic: str | None = None) -> nx.DiGraph:
        """Build hierarchy and temporal/concept edges, and persist chunks in ChromaDB."""
        self._initialize_chroma()
        macro_id = f"lecture:{self.lecture_id}"
        self.graph.add_node(macro_id, level="macro", type="lecture", topic=topic or "Lecture")

        previous_chunk: str | None = None
        for index, chunk in enumerate(chunks):
            meso_id = f"meso:{chunk.chunk_id}"
            terms = self._terms(chunk.text)
            self.graph.add_node(meso_id, level="meso", type="discourse_chunk", text=chunk.text,
                                start_time=chunk.start_time, end_time=chunk.end_time,
                                speaker_id=chunk.speaker_id, embedding=chunk.embedding, terms=terms)
            self.graph.add_edge(macro_id, meso_id, relation="CONTAINS")

            speaker_id = f"speaker:{chunk.speaker_id}"
            self.graph.add_node(speaker_id, level="speaker", type="speaker", name=chunk.speaker_id)
            self.graph.add_edge(meso_id, speaker_id, relation="SPOKEN_BY")

            if previous_chunk:
                self.graph.add_edge(previous_chunk, meso_id, relation="NEXT_TEMPORAL")

            micro_id = f"micro:{chunk.chunk_id}:utterance"
            self.graph.add_node(micro_id, level="micro", type="utterance", text=chunk.text,
                                start_time=chunk.start_time, end_time=chunk.end_time,
                                speaker_id=chunk.speaker_id)
            self.graph.add_edge(meso_id, micro_id, relation="CONTAINS")

            for term in terms:
                entity_id = f"entity:{term}"
                self.graph.add_node(entity_id, level="micro", type="technical_entity", name=term)
                self.graph.add_edge(micro_id, entity_id, relation="MENTIONS")

            previous_chunk = meso_id

        # Link chunks that share terms, with bounded concept-overlap edges.
        meso_nodes = [n for n, d in self.graph.nodes(data=True) if d.get("level") == "meso"]
        for i, left in enumerate(meso_nodes):
            left_terms = set(self.graph.nodes[left].get("terms", []))
            for right in meso_nodes[i + 1:]:
                right_terms = set(self.graph.nodes[right].get("terms", []))
                if left_terms.intersection(right_terms):
                    shared = sorted(left_terms.intersection(right_terms))
                    self.graph.add_edge(left, right, relation="CONCEPT_LINK", terms=shared)

        if self.collection is not None and chunks:
            ids = [chunk.chunk_id for chunk in chunks]
            documents = [chunk.text for chunk in chunks]
            embeddings = [chunk.embedding.tolist() for chunk in chunks]
            metadatas = [{"lecture_id": self.lecture_id, "start_time": chunk.start_time,
                          "end_time": chunk.end_time, "speaker_id": chunk.speaker_id,
                          "chunk_id": chunk.chunk_id} for chunk in chunks]
            try:
                self.collection.upsert(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)
            except Exception as exc:
                print(f"Warning: ChromaDB upsert failed: {exc}")

        self.initialized = True
        return self.graph

    def get_chunk_node(self, chunk_id: str) -> str:
        return f"meso:{chunk_id}"
