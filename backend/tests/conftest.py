"""Shared test setup. Each test gets a brand-new temporary database."""
import os
import sys
import tempfile
from pathlib import Path

# Settings are read when the app is imported, so set them first.
_tmp = tempfile.mkdtemp(prefix="thinkbot_tests_")
os.environ["DATABASE_URL"] = "sqlite:///" + Path(_tmp, "test.db").as_posix()
os.environ["PBKDF2_ITERATIONS"] = "1000"  # fast hashing for tests only
os.environ["MAX_FAILED_LOGINS"] = "5"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, engine, init_db  # noqa: E402
from app.main import app  # noqa: E402
from app.routes import auth as auth_routes  # noqa: E402


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    init_db()
    auth_routes._failed.clear()
    with TestClient(app) as c:
        yield c


def register(client, email="asha@example.com", name="Asha Kumar", password="secret123"):
    r = client.post("/api/auth/register", json={"name": name, "email": email, "password": password})
    assert r.status_code == 201, r.text
    return {"Authorization": "Bearer " + r.json()["data"]["token"]}


@pytest.fixture()
def auth(client):
    return register(client)


@pytest.fixture()
def second_auth(client):
    return register(client, email="ravi@example.com", name="Ravi Singh")
