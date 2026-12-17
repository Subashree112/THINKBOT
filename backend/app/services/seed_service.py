"""Loads the learning content (questions, lessons, debug exercises) into the database.

Safe to run on every start-up: existing rows are updated in place (so student
progress that points at them is never lost) and new content is inserted.
"""
from __future__ import annotations

import zlib

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..content import lessons_c, lessons_cpp, lessons_java, lessons_python
from ..content.aptitude_questions import QUESTIONS
from ..content.aptitude_topics import TOPICS
from ..content.debug_exercises import EXERCISES
from ..content.programming_questions import PROGRAMMING_QUESTIONS
from ..models import DebugExercise, Lesson, Question

LESSON_MODULES = [lessons_python, lessons_java, lessons_c, lessons_cpp]
TOPIC_CATEGORY = {t["slug"]: t["category"] for t in TOPICS}


def _balanced(text: str, options: list, answer: int) -> tuple[list, int]:
    """Rotate the options so the correct answer is spread evenly over A, B, C and D.

    The target position comes from a checksum of the question text, so the same
    question always gets the same layout (stable for students' saved history).
    """
    target = zlib.crc32(text.encode("utf-8")) % len(options)
    shift = (target - answer) % len(options)
    if shift:
        options = options[-shift:] + options[:-shift]
    return list(options), target


def _seed_questions(db: Session) -> None:
    existing = {(q.category, q.topic, q.text): q for q in db.scalars(select(Question))}

    def upsert(category: str, topic: str, items) -> None:
        for text, options, answer, explanation in items:
            options, answer = _balanced(text, options, answer)
            row = existing.get((category, topic, text))
            if row is None:
                db.add(Question(category=category, topic=topic, text=text, options=options,
                                correct_index=answer, explanation=explanation))
            else:
                row.options, row.correct_index, row.explanation = options, answer, explanation

    for slug, items in QUESTIONS.items():
        upsert(TOPIC_CATEGORY[slug], slug, items)
    for slug, items in PROGRAMMING_QUESTIONS.items():
        upsert("programming", slug, items)


def _seed_lessons(db: Session) -> None:
    existing = {(l.language, l.slug): l for l in db.scalars(select(Lesson))}
    for module in LESSON_MODULES:
        for position, data in enumerate(module.LESSONS, start=1):
            row = existing.get((module.LANGUAGE, data["slug"]))
            if row is None:
                row = Lesson(language=module.LANGUAGE, slug=data["slug"], position=position)
                db.add(row)
            row.position = position
            for key, value in data.items():
                if key != "slug":
                    setattr(row, key, value)


def _seed_debug(db: Session) -> None:
    existing = {(e.language, e.slug): e for e in db.scalars(select(DebugExercise))}
    counters: dict[str, int] = {}
    for data in EXERCISES:
        lang = data["language"]
        counters[lang] = counters.get(lang, 0) + 1
        row = existing.get((lang, data["slug"]))
        if row is None:
            row = DebugExercise(language=lang, slug=data["slug"], position=counters[lang])
            db.add(row)
        row.position = counters[lang]
        for key, value in data.items():
            if key not in ("language", "slug", "expected_output"):
                setattr(row, key, value)


def seed_content(db: Session) -> None:
    _seed_questions(db)
    _seed_lessons(db)
    _seed_debug(db)
    db.commit()
