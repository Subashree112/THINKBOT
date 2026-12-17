"""Helpers shared by several route files."""
from __future__ import annotations

from ..models import Question


def public_question(q: Question, **extra) -> dict:
    """A question as the student sees it BEFORE answering: no answer, no explanation."""
    return {"id": q.id, "text": q.text, "options": q.options, **extra}


def graded_question(q: Question, selected: int | None) -> dict:
    """A question after submission: now the answer and explanation are revealed."""
    return {
        "id": q.id,
        "text": q.text,
        "options": q.options,
        "selected_index": selected,
        "correct_index": q.correct_index,
        "is_correct": selected is not None and selected == q.correct_index,
        "explanation": q.explanation,
    }
