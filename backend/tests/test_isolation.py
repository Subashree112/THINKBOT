"""Different students must never see or change each other's data."""
from test_mock_tests import correct_map, start
from test_aptitude import _answer_all


def test_progress_is_per_user(client, auth, second_auth):
    _answer_all(client, auth, "percentages", correct_for={0, 1, 2, 3})
    mine = client.get("/api/progress", headers=auth).json()["data"]
    theirs = client.get("/api/progress", headers=second_auth).json()["data"]
    assert mine["overview"]["attempted"] == 4
    assert theirs["overview"]["attempted"] == 0 and theirs["is_new_account"] is True


def test_mock_tests_are_private(client, auth, second_auth):
    t = start(client, auth, questions_per_section=1)
    assert client.get(f"/api/mock-tests/{t['id']}", headers=second_auth).status_code == 404
    assert client.post(f"/api/mock-tests/{t['id']}/submit", json={"answers": []}, headers=second_auth).status_code == 404
    assert client.get("/api/mock-tests/active", headers=second_auth).json()["data"] is None
    client.post(f"/api/mock-tests/{t['id']}/submit", json={"answers": []}, headers=auth)
    assert client.get("/api/mock-tests", headers=second_auth).json()["data"] == []
    assert client.get(f"/api/mock-tests/{t['id']}", headers=second_auth).status_code == 404


def test_lesson_and_debug_progress_are_private(client, auth, second_auth):
    from app.database import SessionLocal
    from app.models import Lesson
    with SessionLocal() as db:
        right = db.query(Lesson).filter_by(language="c", slug="loops").one().check_correct_index
    client.post("/api/lessons/c/loops/check", json={"selected_index": right}, headers=auth)
    assert client.get("/api/lessons/c/loops", headers=auth).json()["data"]["completed"] is True
    assert client.get("/api/lessons/c/loops", headers=second_auth).json()["data"]["completed"] is False
    ex_id = client.get("/api/debug/exercises", headers=auth).json()["data"][0]["id"]
    client.post(f"/api/debug/exercises/{ex_id}/submit", json={"code": "x"}, headers=auth)
    assert client.get(f"/api/debug/exercises/{ex_id}/solution", headers=auth).status_code == 200
    assert client.get(f"/api/debug/exercises/{ex_id}/solution", headers=second_auth).status_code == 403


def test_tutor_history_is_private(client, auth, second_auth):
    client.post("/api/tutor/ask", headers=auth, json={"message": "explain percentages"})
    assert client.get("/api/tutor/history", headers=second_auth).json()["data"]["items"] == []


def test_token_of_one_user_never_returns_another(client, auth, second_auth):
    a = client.get("/api/auth/me", headers=auth).json()["data"]["user"]["email"]
    b = client.get("/api/auth/me", headers=second_auth).json()["data"]["user"]["email"]
    assert a == "asha@example.com" and b == "ravi@example.com"
