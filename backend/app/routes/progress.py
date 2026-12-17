"""Dashboard and analytics (all numbers come from the database)."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..errors import ok
from ..models import User
from ..security import get_current_user
from ..services.analytics_service import build_progress

router = APIRouter(prefix="/api", tags=["progress"])


@router.get("/progress")
def progress(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return ok(build_progress(db, user))


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return ok({"user": {"id": user.id, "name": user.name, "email": user.email}, "progress": build_progress(db, user)})
