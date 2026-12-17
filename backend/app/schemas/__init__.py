"""Pydantic models: they validate every request body and describe response data."""
from __future__ import annotations

import re
from pydantic import BaseModel, ConfigDict, Field, field_validator

from ..security import password_problems

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: str = Field(max_length=255)
    password: str

    @field_validator("name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        v = " ".join(v.split())
        if len(v) < 2:
            raise ValueError("Name must have at least 2 characters.")
        return v

    @field_validator("email")
    @classmethod
    def clean_email(cls, v: str) -> str:
        v = v.strip().lower()
        if not EMAIL_RE.match(v):
            raise ValueError("Enter a valid email address.")
        return v

    @field_validator("password")
    @classmethod
    def check_password(cls, v: str) -> str:
        problems = password_problems(v)
        if problems:
            raise ValueError("Password needs " + ", ".join(problems) + ".")
        return v


class LoginRequest(BaseModel):
    email: str = Field(max_length=255)
    password: str = Field(max_length=128)

    @field_validator("email")
    @classmethod
    def clean_email(cls, v: str) -> str:
        return v.strip().lower()


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str


class AnswerIn(BaseModel):
    question_id: int
    selected_index: int | None = Field(default=None, ge=0, le=9)


class QuizSubmit(BaseModel):
    answers: list[AnswerIn] = Field(min_length=1, max_length=50)


class DebugSubmit(BaseModel):
    code: str = Field(min_length=1, max_length=5000)
    identified_index: int | None = Field(default=None, ge=0, le=9)


class LessonCheck(BaseModel):
    selected_index: int = Field(ge=0, le=9)


class TutorRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)
    language: str | None = Field(default=None, pattern="^(python|java|c|cpp)$")
    topic: str | None = Field(default=None, max_length=60)

    @field_validator("message")
    @classmethod
    def strip_message(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Message cannot be empty.")
        return v


class MockStart(BaseModel):
    questions_per_section: int = Field(default=5, ge=1, le=10)
    duration_minutes: int = Field(default=20, ge=1, le=120)


class MockSubmit(BaseModel):
    answers: list[AnswerIn] = Field(default_factory=list, max_length=100)
