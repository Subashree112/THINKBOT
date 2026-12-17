"""Registration, login, logout and "who am I"."""
from __future__ import annotations

import time

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..errors import ApiError, ok
from ..models import User
from ..schemas import LoginRequest, RegisterRequest, UserOut
from ..security import (
    create_session,
    get_current_user,
    get_token,
    hash_password,
    revoke_session,
    verify_password,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])

# email -> [failed attempts, time of first failure]. Kept in memory (resets on restart).
_failed: dict[str, list] = {}
# A real-looking hash so a missing account takes as long to check as a wrong password.
_DUMMY_HASH = hash_password("not-a-real-password-1")


def _check_lockout(email: str) -> None:
    entry = _failed.get(email)
    if not entry:
        return
    count, first = entry
    if time.time() - first > settings.lockout_seconds:
        _failed.pop(email, None)
    elif count >= settings.max_failed_logins:
        raise ApiError(429, "too_many_attempts", "Too many failed logins. Please wait a few minutes and try again.")


def _record_failure(email: str) -> None:
    entry = _failed.setdefault(email, [0, time.time()])
    entry[0] += 1


@router.post("/register", status_code=201)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == body.email)):
        raise ApiError(409, "email_taken", "An account with this email already exists. Try logging in.")
    user = User(name=body.name, email=body.email, password_hash=hash_password(body.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:  # two requests with the same email at the same moment
        db.rollback()
        raise ApiError(409, "email_taken", "An account with this email already exists. Try logging in.")
    token = create_session(db, user)
    return ok({"user": UserOut.model_validate(user).model_dump(), "token": token})


@router.post("/login")
def login(body: LoginRequest, db: Session = Depends(get_db)):
    _check_lockout(body.email)
    user = db.scalar(select(User).where(User.email == body.email))
    valid = verify_password(body.password, user.password_hash if user else _DUMMY_HASH)
    if not user or not valid:
        _record_failure(body.email)
        raise ApiError(401, "invalid_credentials", "Incorrect email or password.")
    _failed.pop(body.email, None)
    token = create_session(db, user)
    return ok({"user": UserOut.model_validate(user).model_dump(), "token": token})


@router.post("/logout")
def logout(token: str = Depends(get_token), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    revoke_session(db, token)
    return ok({"message": "Logged out."})


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return ok({"user": UserOut.model_validate(user).model_dump()})
