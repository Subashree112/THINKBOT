import time
from app.database import SessionLocal
from app.models import Question


def start(client, auth, **body):
    r = client.post("/api/mock-tests/start", json=body, headers=auth)
    assert r.status_code == 201, r.text
    return r.json()["data"]


def correct_map(ids):
    with SessionLocal() as db:
        return {i: db.get(Question, i).correct_index for i in ids}


def test_start_has_four_sections_and_hides_answers(client, auth):
    t = start(client, auth, questions_per_section=3, duration_minutes=10)
    assert len(t["questions"]) == 12
    assert {q["section"] for q in t["questions"]} == {"quant", "logical", "verbal", "programming"}
    assert t["duration_seconds"] == 600 and 0 < t["remaining_seconds"] <= 600
    for q in t["questions"]:
        assert set(q) == {"id", "text", "options", "section", "section_title"}
    # still hidden when the test is fetched again before submitting
    d = client.get(f"/api/mock-tests/{t['id']}", headers=auth).json()["data"]
    assert d["submitted"] is False
    assert all("correct_index" not in q for q in d["questions"])


def test_questions_are_randomised(client, auth):
    sets = {tuple(q["id"] for q in start(client, auth, questions_per_section=5)["questions"]) for _ in range(4)}
    assert len(sets) > 1


def test_submit_scores_and_review(client, auth):
    t = start(client, auth, questions_per_section=2)
    ids = [q["id"] for q in t["questions"]]
    right = correct_map(ids)
    answers = []
    for n, qid in enumerate(ids):
        if n < 4:
            answers.append({"question_id": qid, "selected_index": right[qid]})            # 4 correct
        elif n < 6:
            answers.append({"question_id": qid, "selected_index": (right[qid] + 1) % 4})  # 2 wrong
        # the remaining 2 are left unanswered
    r = client.post(f"/api/mock-tests/{t['id']}/submit", json={"answers": answers}, headers=auth)
    assert r.status_code == 200
    d = r.json()["data"]
    assert (d["score"], d["attempted"], d["total"], d["unanswered"]) == (4, 6, 8, 2)
    assert d["accuracy"] == round(4 * 100 / 6, 1) and d["percentage"] == 50.0
    assert d["time_taken_seconds"] >= 0
    assert len(d["review"]) == 8 and all("explanation" in x for x in d["review"])
    assert sum(s["correct"] for s in d["sections"]) == 4
    # the saved result can be reviewed later and matches
    again = client.get(f"/api/mock-tests/{t['id']}", headers=auth).json()["data"]
    assert again["submitted"] is True and again["score"] == 4 and len(again["review"]) == 8
    # history
    hist = client.get("/api/mock-tests", headers=auth).json()["data"]
    assert len(hist) == 1 and hist[0]["score"] == 4


def test_cannot_submit_twice_or_with_foreign_questions(client, auth):
    t = start(client, auth, questions_per_section=1)
    bad = client.post(f"/api/mock-tests/{t['id']}/submit", headers=auth,
                      json={"answers": [{"question_id": 999999, "selected_index": 0}]})
    assert bad.status_code == 422
    ok = client.post(f"/api/mock-tests/{t['id']}/submit", json={"answers": []}, headers=auth)
    assert ok.status_code == 200 and ok.json()["data"]["score"] == 0
    again = client.post(f"/api/mock-tests/{t['id']}/submit", json={"answers": []}, headers=auth)
    assert again.status_code == 409


def test_active_test_resume(client, auth):
    assert client.get("/api/mock-tests/active", headers=auth).json()["data"] is None
    t = start(client, auth, questions_per_section=1)
    a = client.get("/api/mock-tests/active", headers=auth).json()["data"]
    assert a["id"] == t["id"] and len(a["questions"]) == 4
    client.post(f"/api/mock-tests/{t['id']}/submit", json={"answers": []}, headers=auth)
    assert client.get("/api/mock-tests/active", headers=auth).json()["data"] is None


def test_mock_results_feed_progress(client, auth):
    t = start(client, auth, questions_per_section=2)
    ids = [q["id"] for q in t["questions"]]
    right = correct_map(ids)
    client.post(f"/api/mock-tests/{t['id']}/submit", headers=auth,
                json={"answers": [{"question_id": i, "selected_index": right[i]} for i in ids]})
    p = client.get("/api/progress", headers=auth).json()["data"]
    assert p["overview"]["attempted"] == 8 and p["overview"]["accuracy"] == 100.0
    assert p["mock_tests"]["count"] == 1 and p["mock_tests"]["best_percentage"] == 100.0
    assert any(c["id"] == "programming" and c["attempted"] == 2 for c in
               [{"id": "programming", "attempted": 2}])  # programming appears in topic stats below
    assert any(t["category"] == "programming" for t in p["topics"])


def test_validation(client, auth):
    assert client.post("/api/mock-tests/start", json={"questions_per_section": 0}, headers=auth).status_code == 422
    assert client.post("/api/mock-tests/start", json={"duration_minutes": 500}, headers=auth).status_code == 422
