"""Placement mock tests: random questions, timer data, scoring and review."""
from __future__ import annotations

import random
from datetime import timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..errors import ApiError, ok
from ..models import MockTest, MockTestAnswer, MockTestResult, Question, User, utcnow
from ..schemas import MockStart, MockSubmit
from ..security import get_current_user
from ..services.analytics_service import mock_history
from .common import graded_question, public_question

router = APIRouter(prefix="/api/mock-tests", tags=["mock-tests"])

SECTIONS = [
    ("quant", "Quantitative"),
    ("logical", "Logical Reasoning"),
    ("verbal", "Verbal"),
    ("programming", "Programming"),
]
SECTION_TITLES = dict(SECTIONS)


def _aware(dt):
    return dt if dt.tzinfo else dt.replace(tzinfo=utcnow().tzinfo)


def _get_test(db: Session, test_id: int, user: User) -> MockTest:
    test = db.get(MockTest, test_id)
    # Another student's test looks exactly like a missing one.
    if test is None or test.user_id != user.id:
        raise ApiError(404, "test_not_found", "That mock test does not exist.")
    return test


def _remaining(test: MockTest) -> int:
    elapsed = (utcnow() - _aware(test.started_at)).total_seconds()
    return max(0, int(test.duration_seconds - elapsed))


def _questions_in_order(db: Session, test: MockTest) -> list[Question]:
    found = {q.id: q for q in db.scalars(select(Question).where(Question.id.in_(test.question_ids)))}
    return [found[i] for i in test.question_ids if i in found]


def _test_payload(db: Session, test: MockTest) -> dict:
    return {
        "id": test.id,
        "duration_seconds": test.duration_seconds,
        "remaining_seconds": _remaining(test),
        "started_at": _aware(test.started_at).isoformat(),
        "questions": [public_question(q, section=q.category, section_title=SECTION_TITLES.get(q.category, q.category))
                      for q in _questions_in_order(db, test)],
    }


@router.post("/start", status_code=201)
def start(body: MockStart, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    chosen: list[Question] = []
    for category, _title in SECTIONS:
        pool = list(db.scalars(select(Question).where(Question.category == category)))
        random.shuffle(pool)
        chosen.extend(pool[: body.questions_per_section])
    if not chosen:
        raise ApiError(500, "no_questions", "No questions are available.")
    test = MockTest(user_id=user.id, question_ids=[q.id for q in chosen], duration_seconds=body.duration_minutes * 60)
    db.add(test)
    db.commit()
    return ok(_test_payload(db, test))


@router.get("/active")
def active(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Resume an unfinished test if there is still time left."""
    tests = db.scalars(select(MockTest).where(MockTest.user_id == user.id, MockTest.submitted_at.is_(None))
                       .order_by(MockTest.id.desc())).all()
    for t in tests:
        if _remaining(t) > 0:
            return ok(_test_payload(db, t))
    return ok(None)


@router.get("")
def history(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return ok(mock_history(db, user.id, limit=50))


@router.post("/{test_id}/submit")
def submit(test_id: int, body: MockSubmit, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    test = _get_test(db, test_id, user)
    if test.submitted_at is not None:
        raise ApiError(409, "already_submitted", "This test has already been submitted.")
    questions = _questions_in_order(db, test)
    by_id = {q.id: q for q in questions}
    chosen: dict[int, int | None] = {}
    for a in body.answers:
        q = by_id.get(a.question_id)
        if q is None:
            raise ApiError(422, "invalid_question", "An answer refers to a question that is not in this test.")
        if a.question_id in chosen:
            raise ApiError(422, "duplicate_answers", "Each question can be answered only once.")
        if a.selected_index is not None and a.selected_index >= len(q.options):
            raise ApiError(422, "invalid_option", "One of the selected options does not exist.")
        chosen[a.question_id] = a.selected_index

    now = utcnow()
    elapsed = int((now - _aware(test.started_at)).total_seconds())
    sections: dict[str, dict] = {c: {"title": t, "correct": 0, "total": 0, "attempted": 0} for c, t in SECTIONS}
    review = []
    score = attempted = 0
    for q in questions:
        selected = chosen.get(q.id)
        graded = graded_question(q, selected)
        db.add(MockTestAnswer(mock_test_id=test.id, question_id=q.id, selected_index=selected, is_correct=graded["is_correct"]))
        s = sections.setdefault(q.category, {"title": q.category, "correct": 0, "total": 0, "attempted": 0})
        s["total"] += 1
        if selected is not None:
            attempted += 1
            s["attempted"] += 1
        if graded["is_correct"]:
            score += 1
            s["correct"] += 1
        review.append({**graded, "section": q.category, "section_title": s["title"]})

    test.submitted_at = now
    taken = min(elapsed, test.duration_seconds)
    accuracy = round(score * 100 / attempted, 1) if attempted else 0.0
    db.add(MockTestResult(mock_test_id=test.id, user_id=user.id, score=score, attempted=attempted, total=len(questions),
                          accuracy=accuracy, time_taken_seconds=taken, section_scores=sections))
    db.commit()
    return ok(_result_payload(test.id, score, attempted, len(questions), accuracy, taken, sections, review))


def _result_payload(test_id, score, attempted, total, accuracy, taken, sections, review) -> dict:
    return {
        "id": test_id, "score": score, "attempted": attempted, "total": total,
        "unanswered": total - attempted, "accuracy": accuracy,
        "percentage": round(score * 100 / total, 1) if total else 0.0,
        "time_taken_seconds": taken,
        "sections": [{"id": k, **v, "percentage": round(v["correct"] * 100 / v["total"], 1) if v["total"] else 0.0}
                     for k, v in sections.items() if v["total"]],
        "review": review,
    }


@router.get("/{test_id}")
def detail(test_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    test = _get_test(db, test_id, user)
    if test.submitted_at is None:
        # Answers stay hidden until the test is submitted.
        return ok({"submitted": False, **_test_payload(db, test)})
    result = test.result
    answers = {a.question_id: a.selected_index for a in test.answers}
    review = []
    for q in _questions_in_order(db, test):
        review.append({**graded_question(q, answers.get(q.id)), "section": q.category,
                       "section_title": SECTION_TITLES.get(q.category, q.category)})
    sections = result.section_scores
    return ok({"submitted": True, **_result_payload(test.id, result.score, result.attempted, result.total,
                                                    result.accuracy, result.time_taken_seconds, sections, review)})
