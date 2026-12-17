"""Progress and analytics, always calculated from the student's own stored records."""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..content.aptitude_topics import CATEGORIES, TOPICS
from ..content.programming_questions import PROGRAMMING_TOPIC_TITLES
from ..models import (
    DebugAttempt,
    DebugExercise,
    Lesson,
    LessonProgress,
    MockTest,
    MockTestAnswer,
    MockTestResult,
    Question,
    QuizAttempt,
    QuizResponse,
    TutorInteraction,
    User,
)

TOPIC_TITLES = {t["slug"]: t["title"] for t in TOPICS} | {
    f"programming:{k}": v for k, v in PROGRAMMING_TOPIC_TITLES.items()
}
CATEGORY_TITLES = {c["id"]: c["title"] for c in CATEGORIES} | {"programming": "Programming"}
LANGUAGE_NAMES = {"python": "Python", "java": "Java", "c": "C", "cpp": "C++"}

DAILY_GOALS = {"questions": 10, "lessons": 1, "debug": 1}


def pct(part: int, whole: int) -> float:
    return round(part * 100 / whole, 1) if whole else 0.0


def _aware(dt: datetime) -> datetime:
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def topic_title(category: str, topic: str) -> str:
    if category == "programming":
        return TOPIC_TITLES.get(f"programming:{topic}", topic)
    return TOPIC_TITLES.get(topic, topic)


def answered_rows(db: Session, user_id: int):
    """All answered practice and mock-test questions: (category, topic, is_correct, when)."""
    quiz = db.execute(
        select(Question.category, Question.topic, QuizResponse.is_correct, QuizAttempt.created_at)
        .join(QuizResponse, QuizResponse.question_id == Question.id)
        .join(QuizAttempt, QuizAttempt.id == QuizResponse.attempt_id)
        .where(QuizAttempt.user_id == user_id, QuizResponse.selected_index.is_not(None))
    ).all()
    mock = db.execute(
        select(Question.category, Question.topic, MockTestAnswer.is_correct, MockTest.submitted_at)
        .join(MockTestAnswer, MockTestAnswer.question_id == Question.id)
        .join(MockTest, MockTest.id == MockTestAnswer.mock_test_id)
        .where(MockTest.user_id == user_id, MockTest.submitted_at.is_not(None),
               MockTestAnswer.selected_index.is_not(None))
    ).all()
    return [tuple(r) for r in quiz] + [tuple(r) for r in mock]


def category_breakdown(rows) -> dict:
    out = {c: {"attempted": 0, "correct": 0} for c in CATEGORY_TITLES}
    for category, _topic, correct, _when in rows:
        out[category]["attempted"] += 1
        out[category]["correct"] += int(bool(correct))
    return {
        c: {
            "id": c,
            "title": CATEGORY_TITLES[c],
            "attempted": v["attempted"],
            "correct": v["correct"],
            "accuracy": pct(v["correct"], v["attempted"]),
        }
        for c, v in out.items()
    }


def topic_breakdown(rows) -> list[dict]:
    agg: dict[tuple, dict] = defaultdict(lambda: {"attempted": 0, "correct": 0})
    for category, topic, correct, _when in rows:
        a = agg[(category, topic)]
        a["attempted"] += 1
        a["correct"] += int(bool(correct))
    result = [
        {
            "category": c,
            "topic": t,
            "title": topic_title(c, t),
            "attempted": v["attempted"],
            "correct": v["correct"],
            "accuracy": pct(v["correct"], v["attempted"]),
        }
        for (c, t), v in agg.items()
    ]
    result.sort(key=lambda r: (r["accuracy"], -r["attempted"]))
    return result


def lesson_stats(db: Session, user_id: int) -> dict:
    totals = dict(db.execute(select(Lesson.language, func.count(Lesson.id)).group_by(Lesson.language)).all())
    done = dict(
        db.execute(
            select(Lesson.language, func.count(LessonProgress.id))
            .join(LessonProgress, LessonProgress.lesson_id == Lesson.id)
            .where(LessonProgress.user_id == user_id)
            .group_by(Lesson.language)
        ).all()
    )
    languages = [
        {"id": lang, "title": LANGUAGE_NAMES.get(lang, lang), "total": total,
         "completed": done.get(lang, 0), "percent": pct(done.get(lang, 0), total)}
        for lang, total in sorted(totals.items())
    ]
    total = sum(totals.values())
    completed = sum(done.values())
    return {"total": total, "completed": completed, "percent": pct(completed, total), "languages": languages}


def debug_stats(db: Session, user_id: int) -> dict:
    total_exercises = db.scalar(select(func.count(DebugExercise.id))) or 0
    attempts = db.scalar(select(func.count(DebugAttempt.id)).where(DebugAttempt.user_id == user_id)) or 0
    correct = db.scalar(
        select(func.count(DebugAttempt.id)).where(DebugAttempt.user_id == user_id, DebugAttempt.is_correct.is_(True))
    ) or 0
    solved = db.scalar(
        select(func.count(func.distinct(DebugAttempt.exercise_id))).where(
            DebugAttempt.user_id == user_id, DebugAttempt.is_correct.is_(True))
    ) or 0
    return {
        "attempts": attempts,
        "correct_attempts": correct,
        "solved": solved,
        "total_exercises": total_exercises,
        "accuracy": pct(correct, attempts),
        "percent_solved": pct(solved, total_exercises),
        "score": solved * 10,  # 10 points for each distinct exercise solved
    }


def mock_history(db: Session, user_id: int, limit: int = 20) -> list[dict]:
    rows = db.scalars(
        select(MockTestResult).where(MockTestResult.user_id == user_id)
        .order_by(MockTestResult.created_at.desc(), MockTestResult.id.desc()).limit(limit)
    ).all()
    return [
        {
            "id": r.mock_test_id,
            "score": r.score,
            "attempted": r.attempted,
            "total": r.total,
            "accuracy": r.accuracy,
            "percentage": pct(r.score, r.total),
            "time_taken_seconds": r.time_taken_seconds,
            "section_scores": r.section_scores,
            "created_at": _aware(r.created_at).isoformat(),
        }
        for r in rows
    ]


def recent_activity(db: Session, user_id: int, limit: int = 10) -> list[dict]:
    events: list[dict] = []
    for a in db.scalars(select(QuizAttempt).where(QuizAttempt.user_id == user_id)
                        .order_by(QuizAttempt.created_at.desc()).limit(limit)):
        events.append({"type": "quiz", "when": _aware(a.created_at),
                       "text": f"Quiz on {topic_title(a.category, a.topic)}: {a.score}/{a.total} correct"})
    for lp, lesson in db.execute(
        select(LessonProgress, Lesson).join(Lesson, Lesson.id == LessonProgress.lesson_id)
        .where(LessonProgress.user_id == user_id).order_by(LessonProgress.completed_at.desc()).limit(limit)
    ):
        events.append({"type": "lesson", "when": _aware(lp.completed_at),
                       "text": f"Completed {LANGUAGE_NAMES.get(lesson.language, lesson.language)} lesson: {lesson.title}"})
    for da, ex in db.execute(
        select(DebugAttempt, DebugExercise).join(DebugExercise, DebugExercise.id == DebugAttempt.exercise_id)
        .where(DebugAttempt.user_id == user_id).order_by(DebugAttempt.created_at.desc()).limit(limit)
    ):
        verdict = "fixed" if da.is_correct else "tried"
        events.append({"type": "debug", "when": _aware(da.created_at),
                       "text": f"Debugging Lab: {verdict} '{ex.title}' ({LANGUAGE_NAMES.get(ex.language, ex.language)})"})
    for r in db.scalars(select(MockTestResult).where(MockTestResult.user_id == user_id)
                        .order_by(MockTestResult.created_at.desc()).limit(limit)):
        events.append({"type": "mock", "when": _aware(r.created_at),
                       "text": f"Mock test: {r.score}/{r.total} correct"})
    for t in db.scalars(select(TutorInteraction).where(TutorInteraction.user_id == user_id)
                        .order_by(TutorInteraction.created_at.desc()).limit(3)):
        events.append({"type": "tutor", "when": _aware(t.created_at),
                       "text": f"Asked the tutor: {t.message[:60]}"})
    events.sort(key=lambda e: e["when"], reverse=True)
    return [{"type": e["type"], "text": e["text"], "when": e["when"].isoformat()} for e in events[:limit]]


def daily_goals(rows, db: Session, user_id: int) -> list[dict]:
    today = datetime.now(timezone.utc).date()
    questions_today = sum(1 for r in rows if r[3] is not None and _aware(r[3]).date() == today)
    lessons_today = sum(
        1 for (lp,) in db.execute(select(LessonProgress).where(LessonProgress.user_id == user_id))
        if _aware(lp.completed_at).date() == today
    )
    debug_today = sum(
        1 for (da,) in db.execute(select(DebugAttempt).where(DebugAttempt.user_id == user_id, DebugAttempt.is_correct.is_(True)))
        if _aware(da.created_at).date() == today
    )
    goals = [
        ("questions", "Answer 10 practice questions", questions_today),
        ("lessons", "Complete 1 programming lesson", lessons_today),
        ("debug", "Fix 1 debugging exercise", debug_today),
    ]
    return [
        {"id": gid, "label": label, "target": DAILY_GOALS[gid], "done": min(done, DAILY_GOALS[gid]),
         "completed": done >= DAILY_GOALS[gid]}
        for gid, label, done in goals
    ]


def recommendations(db: Session, user_id: int, topics: list[dict], lessons: dict, debug: dict, attempted: int) -> list[dict]:
    recs: list[dict] = []
    if attempted == 0 and lessons["completed"] == 0 and debug["attempts"] == 0:
        return [
            {"title": "Start with Percentages", "text": "Read the short lesson, then take the 4-question quiz.", "link": "/app/aptitude/quant/percentages"},
            {"title": "Try your first programming lesson", "text": "Pick Python, Java, C or C++ and complete lesson 1.", "link": "/app/programming"},
            {"title": "Fix your first bug", "text": "The Debugging Lab has small, friendly exercises.", "link": "/app/debugging"},
        ]
    weak = [t for t in topics if t["attempted"] >= 2 and t["accuracy"] < 70][:2]
    for t in weak:
        link = "/app/mock-tests" if t["category"] == "programming" else f"/app/aptitude/{t['category']}/{t['topic']}"
        recs.append({"title": f"Revise {t['title']}", "text": f"Your accuracy here is {t['accuracy']}%. Re-read the notes and retry the quiz.", "link": link})
    done_ids = select(LessonProgress.lesson_id).where(LessonProgress.user_id == user_id)
    nxt = db.scalars(select(Lesson).where(Lesson.id.not_in(done_ids)).order_by(Lesson.position, Lesson.language)).first()
    if nxt:
        recs.append({"title": f"Next lesson: {nxt.title}", "text": f"Continue in {LANGUAGE_NAMES.get(nxt.language, nxt.language)}.", "link": f"/app/programming/{nxt.language}/{nxt.slug}"})
    if debug["solved"] < debug["total_exercises"]:
        recs.append({"title": "Keep debugging", "text": f"You have fixed {debug['solved']} of {debug['total_exercises']} exercises.", "link": "/app/debugging"})
    if attempted >= 10:
        recs.append({"title": "Take a timed mock test", "text": "Test yourself across all four sections.", "link": "/app/mock-tests"})
    return recs[:4]


def build_progress(db: Session, user: User) -> dict:
    rows = answered_rows(db, user.id)
    attempted = len(rows)
    correct = sum(1 for r in rows if r[2])
    cats = category_breakdown(rows)
    topics = topic_breakdown(rows)
    lessons = lesson_stats(db, user.id)
    debug = debug_stats(db, user.id)
    history = mock_history(db, user.id)

    aptitude_attempted = sum(cats[c]["attempted"] for c in ("quant", "logical", "verbal"))
    aptitude_correct = sum(cats[c]["correct"] for c in ("quant", "logical", "verbal"))
    topics_total = len(TOPICS)
    topics_tried = len({t["topic"] for t in topics if t["category"] != "programming"})

    return {
        "overview": {
            "attempted": attempted,
            "correct": correct,
            "incorrect": attempted - correct,
            "accuracy": pct(correct, attempted),
        },
        "aptitude": {
            "attempted": aptitude_attempted,
            "correct": aptitude_correct,
            "accuracy": pct(aptitude_correct, aptitude_attempted),
            "topics_total": topics_total,
            "topics_tried": topics_tried,
            "percent_topics_tried": pct(topics_tried, topics_total),
            "categories": [cats[c["id"]] for c in CATEGORIES],
        },
        "programming": lessons,
        "debugging": debug,
        "topics": topics,
        "mock_tests": {"count": len(history), "history": history,
                       "best_percentage": max((h["percentage"] for h in history), default=0.0)},
        "recent_activity": recent_activity(db, user.id),
        "daily_goals": daily_goals(rows, db, user.id),
        "recommendations": recommendations(db, user.id, topics, lessons, debug, attempted),
        "is_new_account": attempted == 0 and lessons["completed"] == 0 and debug["attempts"] == 0 and not history,
    }
