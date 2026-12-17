"""Programming Academy: lessons and completion tracking."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..errors import ApiError, ok
from ..models import Lesson, LessonProgress, User
from ..schemas import LessonCheck
from ..security import get_current_user

router = APIRouter(prefix="/api/lessons", tags=["lessons"])

LANGUAGES = {
    "python": ("Python", "Readable and beginner-friendly. Great for first-time programmers."),
    "java": ("Java", "Object-oriented and widely used in placements and enterprise software."),
    "c": ("C", "Close to the machine. Teaches memory, pointers and how programs really work."),
    "cpp": ("C++", "C plus classes and a powerful library. Popular for coding interviews."),
}


def _language_or_404(language: str) -> str:
    if language not in LANGUAGES:
        raise ApiError(404, "language_not_found", "That programming language is not available.")
    return language


def _completed_ids(db: Session, user_id: int) -> set[int]:
    return set(db.scalars(select(LessonProgress.lesson_id).where(LessonProgress.user_id == user_id)))


def _get_lesson(db: Session, language: str, slug: str) -> Lesson:
    _language_or_404(language)
    lesson = db.scalar(select(Lesson).where(Lesson.language == language, Lesson.slug == slug))
    if lesson is None:
        raise ApiError(404, "lesson_not_found", "That lesson does not exist.")
    return lesson


@router.get("/languages")
def languages(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    totals = dict(db.execute(select(Lesson.language, func.count(Lesson.id)).group_by(Lesson.language)).all())
    done = dict(db.execute(
        select(Lesson.language, func.count(LessonProgress.id))
        .join(LessonProgress, LessonProgress.lesson_id == Lesson.id)
        .where(LessonProgress.user_id == user.id).group_by(Lesson.language)
    ).all())
    return ok([
        {"id": lid, "title": title, "description": desc,
         "total": totals.get(lid, 0), "completed": done.get(lid, 0)}
        for lid, (title, desc) in LANGUAGES.items()
    ])


@router.get("/{language}")
def lesson_list(language: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _language_or_404(language)
    done = _completed_ids(db, user.id)
    lessons = db.scalars(select(Lesson).where(Lesson.language == language).order_by(Lesson.position)).all()
    return ok({
        "language": {"id": language, "title": LANGUAGES[language][0], "description": LANGUAGES[language][1]},
        "lessons": [
            {"slug": l.slug, "position": l.position, "title": l.title, "level": l.level,
             "summary": l.summary, "completed": l.id in done}
            for l in lessons
        ],
    })


@router.get("/{language}/{slug}")
def lesson_detail(language: str, slug: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    lesson = _get_lesson(db, language, slug)
    siblings = db.scalars(select(Lesson).where(Lesson.language == language).order_by(Lesson.position)).all()
    index = next(i for i, s in enumerate(siblings) if s.id == lesson.id)
    return ok({
        "language": language, "language_title": LANGUAGES[language][0],
        "slug": lesson.slug, "position": lesson.position, "total_lessons": len(siblings),
        "level": lesson.level, "title": lesson.title, "summary": lesson.summary,
        "concept": lesson.concept, "example_code": lesson.example_code,
        "example_output": lesson.example_output, "code_explanation": lesson.code_explanation,
        "common_mistakes": lesson.common_mistakes, "practice_task": lesson.practice_task,
        "check": {"question": lesson.check_question, "options": lesson.check_options},
        "completed": lesson.id in _completed_ids(db, user.id),
        "previous": siblings[index - 1].slug if index > 0 else None,
        "next": siblings[index + 1].slug if index < len(siblings) - 1 else None,
    })


@router.post("/{language}/{slug}/check")
def check_lesson(language: str, slug: str, body: LessonCheck, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    lesson = _get_lesson(db, language, slug)
    if body.selected_index >= len(lesson.check_options):
        raise ApiError(422, "invalid_option", "That option does not exist.")
    correct = body.selected_index == lesson.check_correct_index
    if correct:
        exists = db.scalar(select(LessonProgress.id).where(
            LessonProgress.user_id == user.id, LessonProgress.lesson_id == lesson.id))
        if exists is None:
            db.add(LessonProgress(user_id=user.id, lesson_id=lesson.id))
            db.commit()
    return ok({
        "correct": correct,
        "completed": correct or lesson.id in _completed_ids(db, user.id),
        # The explanation is only shown once the student has the right answer.
        "explanation": lesson.check_explanation if correct else "Not quite. Re-read the concept and the code explanation, then try again.",
    })
