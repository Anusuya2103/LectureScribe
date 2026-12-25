"""Bloom-aligned pedagogical asset generation with Pydantic schemas."""

from __future__ import annotations

import json
import re
from typing import Callable, Literal, Sequence

from pydantic import BaseModel, Field, model_validator


class Flashcard(BaseModel):
    concept: str = Field(min_length=1)
    definition: str = Field(min_length=1)
    bloom_level: Literal["Remember", "Understand", "Apply", "Analyze"]
    timestamp_ref: str


class MCQ(BaseModel):
    question: str = Field(min_length=1)
    options: list[str]
    correct_idx: int
    explanation: str = Field(min_length=1)
    bloom_level: Literal["Understand", "Apply", "Analyze", "Evaluate"]

    @model_validator(mode="after")
    def validate_options_and_answer(self) -> "MCQ":
        if len(self.options) != 4:
            raise ValueError("MCQ must contain exactly four options")
        if not 0 <= self.correct_idx < len(self.options):
            raise ValueError("correct_idx is outside the options array")
        if len(set(option.lower() for option in self.options)) != 4:
            raise ValueError("MCQ options must be distinct")
        return self


class PedagogicalAssetGenerator:
    """Generate structured flashcards and MCQs from lecture context."""

    def __init__(self, llm_call: Callable[[str], str] | None = None) -> None:
        self.llm_call = llm_call

    @staticmethod
    def _contexts(context_chunks: Sequence[dict | str]) -> list[dict]:
        contexts: list[dict] = []
        for index, chunk in enumerate(context_chunks):
            if isinstance(chunk, dict):
                contexts.append(chunk)
            else:
                contexts.append({"text": str(chunk), "start_time": 0.0, "end_time": 0.0,
                                 "speaker_id": "Unknown", "chunk_id": f"chunk_{index}"})
        return contexts

    @staticmethod
    def _concept(text: str) -> str:
        sentence = text.strip().split(".")[0]
        words = re.findall(r"[A-Za-z][A-Za-z0-9_-]*", sentence)
        if len(words) >= 3:
            return " ".join(words[:3])
        return sentence[:60] or "Lecture concept"

    @staticmethod
    def _timestamp(context: dict) -> str:
        start = float(context.get("start_time", 0.0) or 0.0)
        end = float(context.get("end_time", start) or start)
        def fmt(value: float) -> str:
            minutes, seconds = divmod(int(value), 60)
            return f"{minutes:02d}:{seconds:02d}"
        return f"{fmt(start)}-{fmt(end)}"

    def _parse_llm_assets(self, prompt: str, schema: type[BaseModel]) -> list[BaseModel]:
        if self.llm_call is None:
            return []
        try:
            raw = self.llm_call(prompt)
            parsed = json.loads(raw)
            items = parsed if isinstance(parsed, list) else parsed.get("items", parsed.get("assets", []))
            if isinstance(items, list):
                return [schema.model_validate(item) for item in items]
        except (json.JSONDecodeError, ValueError, TypeError):
            return []
        return []

    def generate_flashcards(self, context_chunks: Sequence[dict | str], num_cards: int = 5) -> list[Flashcard]:
        """Generate validated flashcards for Remember/Understand/Apply/Analyze levels."""
        contexts = self._contexts(context_chunks)
        bloom_levels = ("Remember", "Understand", "Apply", "Analyze")
        prompt_context = "\n".join(str(c.get("text", c)) for c in contexts)
        parsed = self._parse_llm_assets(
            f"Create {num_cards} flashcards as JSON matching the Flashcard schema.\nContext:\n{prompt_context}", Flashcard
        )
        if parsed:
            return [item for item in parsed[:num_cards] if isinstance(item, Flashcard)]

        cards: list[Flashcard] = []
        for i, context in enumerate(contexts[:num_cards]):
            text = str(context.get("text", "")).strip()
            if not text:
                continue
            concept = self._concept(text)
            definition = text[:400].rstrip(" .") + "."
            cards.append(Flashcard(concept=concept, definition=definition,
                                   bloom_level=bloom_levels[i % len(bloom_levels)],
                                   timestamp_ref=self._timestamp(context)))
        return cards

    def generate_mcqs(self, context_chunks: Sequence[dict | str], num_questions: int = 5) -> list[MCQ]:
        """Generate validated four-option Bloom-aligned MCQs."""
        contexts = self._contexts(context_chunks)
        bloom_levels = ("Understand", "Apply", "Analyze", "Evaluate")
        prompt_context = "\n".join(str(c.get("text", c)) for c in contexts)
        parsed = self._parse_llm_assets(
            f"Create {num_questions} MCQs as JSON matching the MCQ schema.\nContext:\n{prompt_context}", MCQ
        )
        if parsed:
            return [item for item in parsed[:num_questions] if isinstance(item, MCQ)]

        mcqs: list[MCQ] = []
        for i, context in enumerate(contexts[:num_questions]):
            text = str(context.get("text", "")).strip()
            if not text:
                continue
            concept = self._concept(text)
            options = [concept, "Unrelated lecture content", "A detail contradicted by the lecture", "Insufficient information"]
            mcqs.append(MCQ(question=f"Which concept is best supported by the lecture context about {concept}?",
                            options=options, correct_idx=0,
                            explanation=f"The lecture states: {text[:220]}",
                            bloom_level=bloom_levels[i % len(bloom_levels)]))
        return mcqs
