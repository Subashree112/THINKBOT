import pytest

LANGS = ["python", "java", "c", "cpp"]


def test_language_overview(client, auth):
    data = client.get("/api/lessons/languages", headers=auth).json()["data"]
    assert [l["id"] for l in data] == LANGS
    assert all(l["total"] == 10 and l["completed"] == 0 for l in data)


@pytest.mark.parametrize("lang", LANGS)
def test_lessons_load(client, auth, lang):
    lst = client.get(f"/api/lessons/{lang}", headers=auth).json()["data"]
    assert len(lst["lessons"]) == 10
    first = client.get(f"/api/lessons/{lang}/{lst['lessons'][0]['slug']}", headers=auth).json()["data"]
    for key in ("concept", "example_code", "example_output", "code_explanation", "practice_task", "common_mistakes"):
        assert first[key]
    assert "correct_index" not in str(first["check"])
    assert first["previous"] is None and first["next"]


def test_unknown_language_and_lesson(client, auth):
    assert client.get("/api/lessons/ruby", headers=auth).status_code == 404
    assert client.get("/api/lessons/python/nope", headers=auth).status_code == 404


def test_lesson_completion_tracking(client, auth):
    from app.database import SessionLocal
    from app.models import Lesson
    with SessionLocal() as db:
        right = db.query(Lesson).filter_by(language="python", slug="loops").one().check_correct_index
    wrong = (right + 1) % 4
    r = client.post("/api/lessons/python/loops/check", json={"selected_index": wrong}, headers=auth).json()["data"]
    assert r["correct"] is False and r["completed"] is False
    r = client.post("/api/lessons/python/loops/check", json={"selected_index": right}, headers=auth).json()["data"]
    assert r["correct"] is True and r["completed"] is True
    client.post("/api/lessons/python/loops/check", json={"selected_index": right}, headers=auth)  # idempotent
    detail = client.get("/api/lessons/python/loops", headers=auth).json()["data"]
    assert detail["completed"] is True
    langs = {l["id"]: l for l in client.get("/api/lessons/languages", headers=auth).json()["data"]}
    assert langs["python"]["completed"] == 1 and langs["java"]["completed"] == 0
    p = client.get("/api/progress", headers=auth).json()["data"]["programming"]
    assert p["completed"] == 1 and p["total"] == 40


def test_debug_list_and_detail_hide_solution(client, auth):
    exercises = client.get("/api/debug/exercises", headers=auth).json()["data"]
    assert len(exercises) == 20
    only_c = client.get("/api/debug/exercises?language=c", headers=auth).json()["data"]
    assert len(only_c) == 5 and all(e["language"] == "c" for e in only_c)
    assert client.get("/api/debug/exercises?language=ruby", headers=auth).status_code == 422
    d = client.get(f"/api/debug/exercises/{exercises[0]['id']}", headers=auth).json()["data"]
    assert d["buggy_code"] and d["hint"]
    assert "fixed_code" not in d and "explanation" not in d
    assert "correct" not in str(d["identify"]).lower().replace("what kind", "")


def test_debug_submission_flow(client, auth):
    from app.database import SessionLocal
    from app.models import DebugExercise
    from app.content.debug_exercises import EXERCISES
    ex_data = EXERCISES[0]
    with SessionLocal() as db:
        ex = db.query(DebugExercise).filter_by(language=ex_data["language"], slug=ex_data["slug"]).one()
        ex_id, right_id = ex.id, ex.identify_correct_index
    # solution is locked before any attempt
    assert client.get(f"/api/debug/exercises/{ex_id}/solution", headers=auth).status_code == 403
    # wrong attempt
    bad = client.post(f"/api/debug/exercises/{ex_id}/submit", headers=auth,
                      json={"code": ex_data["buggy_code"], "identified_index": (right_id + 1) % 4}).json()["data"]
    assert bad["is_correct"] is False and bad["identified_correct"] is False
    assert "explanation" not in bad and "fixed_code" not in bad
    # solution unlocked after an attempt
    assert client.get(f"/api/debug/exercises/{ex_id}/solution", headers=auth).status_code == 200
    # right attempt
    good = client.post(f"/api/debug/exercises/{ex_id}/submit", headers=auth,
                       json={"code": ex_data["fixed_code"], "identified_index": right_id}).json()["data"]
    assert good["is_correct"] is True and good["identified_correct"] is True and good["explanation"]
    dbg = client.get("/api/progress", headers=auth).json()["data"]["debugging"]
    assert dbg["attempts"] == 2 and dbg["correct_attempts"] == 1 and dbg["solved"] == 1 and dbg["score"] == 10


def test_debug_code_is_never_executed(client, auth):
    """A malicious submission is only treated as text and simply marked wrong."""
    ex_id = client.get("/api/debug/exercises?language=python", headers=auth).json()["data"][0]["id"]
    evil = "import os\nos.system('echo hacked > /tmp/thinkbot_hacked.txt')\n"
    r = client.post(f"/api/debug/exercises/{ex_id}/submit", headers=auth, json={"code": evil})
    assert r.status_code == 200 and r.json()["data"]["is_correct"] is False
    import os
    assert not os.path.exists("/tmp/thinkbot_hacked.txt")


def test_debug_code_length_limit(client, auth):
    ex_id = client.get("/api/debug/exercises", headers=auth).json()["data"][0]["id"]
    r = client.post(f"/api/debug/exercises/{ex_id}/submit", headers=auth, json={"code": "x" * 6000})
    assert r.status_code == 422
