"""Debugging Lab. Student code is only checked as text and is never executed."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..errors import ApiError, ok
from ..models import DebugAttempt, DebugExercise, User
from ..schemas import DebugSubmit
from ..security import get_current_user
from ..services.debug_service import check_submission

router = APIRouter(prefix="/api/debug", tags=["debugging"])
LANGUAGE_TITLES = {"python": "Python", "java": "Java", "c": "C", "cpp": "C++"}


def _exercise_or_404(db: Session, exercise_id: int) -> DebugExercise:
    ex = db.get(DebugExercise, exercise_id)
    if ex is None:
        raise ApiError(404, "exercise_not_found", "That exercise does not exist.")
    return ex


@router.get("/exercises")
def list_exercises(language: str | None = Query(default=None), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if language is not None and language not in LANGUAGE_TITLES:
        raise ApiError(422, "invalid_language", "Choose python, java, c or cpp.")
    query = select(DebugExercise).order_by(DebugExercise.language, DebugExercise.position)
    if language:
        query = query.where(DebugExercise.language == language)
    solved = set(db.scalars(select(DebugAttempt.exercise_id).where(DebugAttempt.user_id == user.id, DebugAttempt.is_correct.is_(True))))
    tried = set(db.scalars(select(DebugAttempt.exercise_id).where(DebugAttempt.user_id == user.id)))
    return ok([
        {"id": e.id, "language": e.language, "language_title": LANGUAGE_TITLES[e.language], "title": e.title,
         "difficulty": e.difficulty, "solved": e.id in solved, "attempted": e.id in tried}
        for e in db.scalars(query)
    ])


@router.get("/exercises/{exercise_id}")
def exercise_detail(exercise_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    e = _exercise_or_404(db, exercise_id)
    attempts = db.scalar(select(DebugAttempt.id).where(DebugAttempt.user_id == user.id, DebugAttempt.exercise_id == e.id).limit(1))
    return ok({
        "id": e.id, "language": e.language, "language_title": LANGUAGE_TITLES[e.language], "title": e.title,
        "difficulty": e.difficulty, "description": e.description, "buggy_code": e.buggy_code, "hint": e.hint,
        "identify": {"question": e.identify_question, "options": e.identify_options},
        "has_attempted": attempts is not None,
    })


@router.post("/exercises/{exercise_id}/submit")
def submit_fix(exercise_id: int, body: DebugSubmit, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    e = _exercise_or_404(db, exercise_id)
    if body.identified_index is not None and body.identified_index >= len(e.identify_options):
        raise ApiError(422, "invalid_option", "That option does not exist.")
    is_correct, problems = check_submission(body.code, e.required_patterns, e.forbidden_patterns)
    identified = None if body.identified_index is None else body.identified_index == e.identify_correct_index
    db.add(DebugAttempt(user_id=user.id, exercise_id=e.id, submitted_code=body.code,
                        identified_correct=identified, is_correct=is_correct))
    db.commit()
    data = {
        "is_correct": is_correct,
        "identified_correct": identified,
        "feedback": "Well done! Your fix removes the bug." if is_correct else " ".join(problems) + " Check the hint and try again.",
        "note": "Your code is checked against the expected fix by text rules. It is not executed.",
    }
    if is_correct:
        data["explanation"] = e.explanation
        data["fixed_code"] = e.fixed_code
    return ok(data)


@router.get("/exercises/{exercise_id}/solution")
def solution(exercise_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """The solution unlocks only after the student has made at least one attempt."""
    e = _exercise_or_404(db, exercise_id)
    tried = db.scalar(select(DebugAttempt.id).where(DebugAttempt.user_id == user.id, DebugAttempt.exercise_id == e.id).limit(1))
    if tried is None:
        raise ApiError(403, "solution_locked", "Make at least one attempt before viewing the solution.")
    return ok({"explanation": e.explanation, "fixed_code": e.fixed_code})
