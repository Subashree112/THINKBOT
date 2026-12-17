"""Aptitude Academy: topics, learning material, quizzes."""
from __future__ import annotations

import random

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..content.aptitude_topics import CATEGORIES, TOPICS
from ..database import get_db
from ..errors import ApiError, ok
from ..models import Question, QuizAttempt, QuizResponse, User
from ..schemas import QuizSubmit
from ..security import get_current_user
from .common import graded_question, public_question

router = APIRouter(prefix="/api/aptitude", tags=["aptitude"])
TOPIC_BY_SLUG = {t["slug"]: t for t in TOPICS}
QUIZ_SIZE = 5


def _topic_or_404(slug: str) -> dict:
    topic = TOPIC_BY_SLUG.get(slug)
    if topic is None:
        raise ApiError(404, "topic_not_found", "That topic does not exist.")
    return topic


@router.get("/categories")
def categories(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    counts = dict(db.execute(select(Question.topic, func.count(Question.id)).where(Question.category != "programming").group_by(Question.topic)).all())
    mine = db.execute(
        select(QuizAttempt.topic, func.count(QuizAttempt.id), func.max(QuizAttempt.score * 100.0 / QuizAttempt.total))
        .where(QuizAttempt.user_id == user.id).group_by(QuizAttempt.topic)
    ).all()
    stats = {t: {"attempts": n, "best": round(best or 0, 1)} for t, n, best in mine}
    result = []
    for cat in CATEGORIES:
        topics = [
            {
                "slug": t["slug"], "title": t["title"], "summary": t["summary"],
                "question_count": counts.get(t["slug"], 0),
                "attempts": stats.get(t["slug"], {}).get("attempts", 0),
                "best_score": stats.get(t["slug"], {}).get("best", 0.0),
            }
            for t in TOPICS if t["category"] == cat["id"]
        ]
        result.append({**cat, "topics": topics,
                       "topics_started": sum(1 for t in topics if t["attempts"])})
    return ok(result)


@router.get("/topics/{slug}")
def topic_material(slug: str, user: User = Depends(get_current_user)):
    return ok(_topic_or_404(slug))


@router.get("/topics/{slug}/questions")
def topic_questions(slug: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _topic_or_404(slug)
    questions = list(db.scalars(select(Question).where(Question.topic == slug, Question.category != "programming")))
    random.shuffle(questions)
    return ok({"topic": slug, "questions": [public_question(q) for q in questions[:QUIZ_SIZE]]})


@router.post("/topics/{slug}/submit")
def submit_quiz(slug: str, body: QuizSubmit, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    topic = _topic_or_404(slug)
    ids = [a.question_id for a in body.answers]
    if len(set(ids)) != len(ids):
        raise ApiError(422, "duplicate_answers", "Each question can be answered only once.")
    questions = {q.id: q for q in db.scalars(select(Question).where(Question.id.in_(ids)))}
    for a in body.answers:
        q = questions.get(a.question_id)
        if q is None or q.topic != slug:
            raise ApiError(422, "invalid_question", "One of the answers is for a question that is not part of this topic.")
        if a.selected_index is not None and a.selected_index >= len(q.options):
            raise ApiError(422, "invalid_option", "One of the selected options does not exist.")

    attempt = QuizAttempt(user_id=user.id, category=topic["category"], topic=slug, score=0, total=len(body.answers))
    results = []
    for a in body.answers:
        q = questions[a.question_id]
        graded = graded_question(q, a.selected_index)
        attempt.responses.append(QuizResponse(question_id=q.id, selected_index=a.selected_index, is_correct=graded["is_correct"]))
        results.append(graded)
    attempt.score = sum(1 for r in results if r["is_correct"])
    db.add(attempt)
    db.commit()
    return ok({
        "attempt_id": attempt.id, "score": attempt.score, "total": attempt.total,
        "percentage": round(attempt.score * 100 / attempt.total, 1), "results": results,
    })
