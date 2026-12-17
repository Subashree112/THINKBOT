"""Personal tutor endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..errors import ok
from ..models import LessonProgress, TutorInteraction, User
from ..schemas import TutorRequest
from ..security import get_current_user
from ..services import analytics_service as analytics
from ..services.tutor_service import DISCLAIMER, TutorContext, get_tutor_engine

router = APIRouter(prefix="/api/tutor", tags=["tutor"])


@router.post("/ask")
def ask(body: TutorRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = analytics.answered_rows(db, user.id)
    weak = [t["title"] for t in analytics.topic_breakdown(rows) if t["attempted"] >= 2 and t["accuracy"] < 70]
    lessons_done = db.scalar(select(func.count(LessonProgress.id)).where(LessonProgress.user_id == user.id)) or 0
    context = TutorContext(language=body.language, topic=body.topic, weak_topics=weak,
                           lessons_done=lessons_done, attempted=len(rows))
    reply = get_tutor_engine().reply(body.message, context)
    db.add(TutorInteraction(user_id=user.id, message=body.message, reply=reply.reply,
                            topic=reply.topic, engine=reply.engine))
    db.commit()
    return ok({"reply": reply.reply, "topic": reply.topic, "suggestions": reply.suggestions,
               "engine": reply.engine, "matched": reply.matched, "disclaimer": reply.disclaimer})


@router.get("/history")
def history(limit: int = Query(default=20, ge=1, le=100), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.scalars(select(TutorInteraction).where(TutorInteraction.user_id == user.id)
                      .order_by(TutorInteraction.id.desc()).limit(limit)).all()
    return ok({
        "disclaimer": DISCLAIMER,
        "items": [{"id": r.id, "message": r.message, "reply": r.reply, "engine": r.engine,
                   "created_at": r.created_at.isoformat()} for r in reversed(rows)],
    })
