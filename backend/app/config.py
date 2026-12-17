"""Application settings.

Settings come from environment variables, optionally loaded from a ".env" file
in the backend folder. A tiny loader is used so no extra package is needed.
"""
from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent  # the "backend" folder


def _load_dotenv() -> None:
    env_file = BASE_DIR / ".env"
    if not env_file.exists():
        return
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        # Real environment variables always win over the .env file.
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_dotenv()


class Settings:
    app_name = "ThinkBot API"
    version = "1.0.0"

    # Read lazily-ish: values are read when the module is imported, so tests set
    # the environment before importing the app.
    database_url = os.environ.get("DATABASE_URL") or f"sqlite:///{(BASE_DIR / 'thinkbot.db').as_posix()}"
    cors_origins = [
        o.strip()
        for o in os.environ.get(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if o.strip()
    ]
    session_days = int(os.environ.get("SESSION_DAYS", "7"))
    tutor_provider = os.environ.get("TUTOR_PROVIDER", "rule_based").strip().lower()
    tutor_api_key = os.environ.get("TUTOR_API_KEY", "")

    # Password hashing: PBKDF2-HMAC-SHA256 from Python's standard library.
    pbkdf2_iterations = int(os.environ.get("PBKDF2_ITERATIONS", "260000"))

    # Login throttling: after this many failed attempts for one email, wait.
    max_failed_logins = int(os.environ.get("MAX_FAILED_LOGINS", "8"))
    lockout_seconds = int(os.environ.get("LOCKOUT_SECONDS", "300"))


settings = Settings()
