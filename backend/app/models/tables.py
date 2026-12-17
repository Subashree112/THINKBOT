"""Database tables for ThinkBot.

Every table that holds a student's private data has a `user_id` foreign key, so
one student can never read or change another student's rows.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


# --------------------------------------------------------------------------- users
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AuthSession(Base):
    """A login token. Only a SHA-256 hash of the token is stored."""

    __tablename__ = "auth_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


# ----------------------------------------------------------------------- questions
class Question(Base):
    """One multiple-choice question (aptitude or programming)."""

    __tablename__ = "questions"
    __table_args__ = (Index("ix_questions_category_topic", "category", "topic"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    # category: quant | logical | verbal | programming
    category: Mapped[str] = mapped_column(String(20), index=True)
    topic: Mapped[str] = mapped_column(String(60), index=True)  # topic slug
    difficulty: Mapped[str] = mapped_column(String(10), default="easy")
    text: Mapped[str] = mapped_column(Text)
    options: Mapped[list] = mapped_column(JSON)
    correct_index: Mapped[int] = mapped_column(Integer)
    explanation: Mapped[str] = mapped_column(Text)


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    category: Mapped[str] = mapped_column(String(20))
    topic: Mapped[str] = mapped_column(String(60), index=True)
    score: Mapped[int] = mapped_column(Integer)
    total: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)

    responses: Mapped[list["QuizResponse"]] = relationship(
        back_populates="attempt", cascade="all, delete-orphan"
    )


class QuizResponse(Base):
    __tablename__ = "quiz_responses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    attempt_id: Mapped[int] = mapped_column(
        ForeignKey("quiz_attempts.id", ondelete="CASCADE"), index=True
    )
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"), index=True)
    selected_index: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_correct: Mapped[bool] = mapped_column(Boolean)

    attempt: Mapped[QuizAttempt] = relationship(back_populates="responses")


# ------------------------------------------------------------------------- lessons
class Lesson(Base):
    __tablename__ = "lessons"
    __table_args__ = (UniqueConstraint("language", "slug", name="uq_lesson_language_slug"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    language: Mapped[str] = mapped_column(String(10), index=True)  # python|java|c|cpp
    slug: Mapped[str] = mapped_column(String(60))
    position: Mapped[int] = mapped_column(Integer)
    level: Mapped[str] = mapped_column(String(15))  # beginner | intermediate
    title: Mapped[str] = mapped_column(String(120))
    summary: Mapped[str] = mapped_column(String(255))
    concept: Mapped[str] = mapped_column(Text)
    example_code: Mapped[str] = mapped_column(Text)
    example_output: Mapped[str] = mapped_column(Text)
    code_explanation: Mapped[list] = mapped_column(JSON)  # list of strings
    common_mistakes: Mapped[list] = mapped_column(JSON)  # list of strings
    practice_task: Mapped[str] = mapped_column(Text)
    check_question: Mapped[str] = mapped_column(Text)
    check_options: Mapped[list] = mapped_column(JSON)
    check_correct_index: Mapped[int] = mapped_column(Integer)
    check_explanation: Mapped[str] = mapped_column(Text)


class LessonProgress(Base):
    __tablename__ = "lesson_progress"
    __table_args__ = (UniqueConstraint("user_id", "lesson_id", name="uq_progress_user_lesson"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    lesson_id: Mapped[int] = mapped_column(ForeignKey("lessons.id"), index=True)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


# ------------------------------------------------------------------------ debugging
class DebugExercise(Base):
    __tablename__ = "debug_exercises"
    __table_args__ = (UniqueConstraint("language", "slug", name="uq_debug_language_slug"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    language: Mapped[str] = mapped_column(String(10), index=True)
    slug: Mapped[str] = mapped_column(String(60))
    position: Mapped[int] = mapped_column(Integer)
    difficulty: Mapped[str] = mapped_column(String(10), default="easy")
    title: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text)
    buggy_code: Mapped[str] = mapped_column(Text)
    fixed_code: Mapped[str] = mapped_column(Text)
    hint: Mapped[str] = mapped_column(Text)
    explanation: Mapped[str] = mapped_column(Text)
    identify_question: Mapped[str] = mapped_column(Text)
    identify_options: Mapped[list] = mapped_column(JSON)
    identify_correct_index: Mapped[int] = mapped_column(Integer)
    # Validation rules (regular expressions checked against the normalised code).
    required_patterns: Mapped[list] = mapped_column(JSON)
    forbidden_patterns: Mapped[list] = mapped_column(JSON)


class DebugAttempt(Base):
    __tablename__ = "debug_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    exercise_id: Mapped[int] = mapped_column(ForeignKey("debug_exercises.id"), index=True)
    submitted_code: Mapped[str] = mapped_column(Text)
    identified_correct: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    is_correct: Mapped[bool] = mapped_column(Boolean)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


# ---------------------------------------------------------------------- mock tests
class MockTest(Base):
    __tablename__ = "mock_tests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    question_ids: Mapped[list] = mapped_column(JSON)  # ordered list of question ids
    duration_seconds: Mapped[int] = mapped_column(Integer)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    answers: Mapped[list["MockTestAnswer"]] = relationship(
        back_populates="mock_test", cascade="all, delete-orphan"
    )
    result: Mapped["MockTestResult | None"] = relationship(
        back_populates="mock_test", cascade="all, delete-orphan", uselist=False
    )


class MockTestAnswer(Base):
    __tablename__ = "mock_test_answers"
    __table_args__ = (UniqueConstraint("mock_test_id", "question_id", name="uq_mock_answer"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    mock_test_id: Mapped[int] = mapped_column(
        ForeignKey("mock_tests.id", ondelete="CASCADE"), index=True
    )
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"), index=True)
    selected_index: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_correct: Mapped[bool] = mapped_column(Boolean)

    mock_test: Mapped[MockTest] = relationship(back_populates="answers")


class MockTestResult(Base):
    __tablename__ = "mock_test_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    mock_test_id: Mapped[int] = mapped_column(
        ForeignKey("mock_tests.id", ondelete="CASCADE"), unique=True
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    score: Mapped[int] = mapped_column(Integer)
    attempted: Mapped[int] = mapped_column(Integer)
    total: Mapped[int] = mapped_column(Integer)
    accuracy: Mapped[float] = mapped_column(Float)  # percent of attempted that were correct
    time_taken_seconds: Mapped[int] = mapped_column(Integer)
    section_scores: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)

    mock_test: Mapped[MockTest] = relationship(back_populates="result")


# ------------------------------------------------------------------------- tutor
class TutorInteraction(Base):
    __tablename__ = "tutor_interactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    message: Mapped[str] = mapped_column(Text)
    reply: Mapped[str] = mapped_column(Text)
    topic: Mapped[str | None] = mapped_column(String(60), nullable=True)
    engine: Mapped[str] = mapped_column(String(30), default="rule_based")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
