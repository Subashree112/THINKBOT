def _categories(client, auth):
    return client.get("/api/aptitude/categories", headers=auth).json()["data"]


def test_categories_and_topics(client, auth):
    cats = _categories(client, auth)
    assert [c["id"] for c in cats] == ["quant", "logical", "verbal"]
    assert [len(c["topics"]) for c in cats] == [10, 9, 7]
    assert all(t["question_count"] >= 4 for c in cats for t in c["topics"])


def test_topic_material(client, auth):
    r = client.get("/api/aptitude/topics/percentages", headers=auth).json()["data"]
    assert r["title"] == "Percentages" and r["examples"] and r["key_points"]
    assert client.get("/api/aptitude/topics/nope", headers=auth).status_code == 404


def test_questions_do_not_reveal_answers(client, auth):
    data = client.get("/api/aptitude/topics/percentages/questions", headers=auth).json()["data"]
    assert len(data["questions"]) == 4
    for q in data["questions"]:
        assert set(q) == {"id", "text", "options"}  # no correct_index, no explanation


def _answer_all(client, auth, slug, correct_for):
    qs = client.get(f"/api/aptitude/topics/{slug}/questions", headers=auth).json()["data"]["questions"]
    from app.database import SessionLocal
    from app.models import Question
    answers = []
    with SessionLocal() as db:
        for i, q in enumerate(qs):
            right = db.get(Question, q["id"]).correct_index
            wrong = (right + 1) % len(q["options"])
            answers.append({"question_id": q["id"], "selected_index": right if i in correct_for else wrong})
    return client.post(f"/api/aptitude/topics/{slug}/submit", json={"answers": answers}, headers=auth), answers


def test_quiz_scoring_and_feedback(client, auth):
    r, _ = _answer_all(client, auth, "percentages", correct_for={0, 1, 2})
    assert r.status_code == 200
    d = r.json()["data"]
    assert (d["score"], d["total"], d["percentage"]) == (3, 4, 75.0)
    assert sum(x["is_correct"] for x in d["results"]) == 3
    assert all("explanation" in x and "correct_index" in x for x in d["results"])


def test_quiz_unanswered_counts_as_incorrect(client, auth):
    qs = client.get("/api/aptitude/topics/averages/questions", headers=auth).json()["data"]["questions"]
    r = client.post("/api/aptitude/topics/averages/submit", headers=auth,
                    json={"answers": [{"question_id": q["id"], "selected_index": None} for q in qs]})
    assert r.json()["data"]["score"] == 0


def test_quiz_rejects_bad_submissions(client, auth):
    qs = client.get("/api/aptitude/topics/percentages/questions", headers=auth).json()["data"]["questions"]
    qid = qs[0]["id"]
    dup = client.post("/api/aptitude/topics/percentages/submit", headers=auth,
                      json={"answers": [{"question_id": qid, "selected_index": 0}, {"question_id": qid, "selected_index": 1}]})
    assert dup.status_code == 422
    wrong_topic = client.post("/api/aptitude/topics/averages/submit", headers=auth,
                              json={"answers": [{"question_id": qid, "selected_index": 0}]})
    assert wrong_topic.status_code == 422
    bad_option = client.post("/api/aptitude/topics/percentages/submit", headers=auth,
                             json={"answers": [{"question_id": qid, "selected_index": 9}]})
    assert bad_option.status_code == 422
    empty = client.post("/api/aptitude/topics/percentages/submit", headers=auth, json={"answers": []})
    assert empty.status_code == 422


def test_progress_updates_after_quiz(client, auth):
    _answer_all(client, auth, "percentages", correct_for={0, 1})
    p = client.get("/api/progress", headers=auth).json()["data"]
    assert p["overview"] == {"attempted": 4, "correct": 2, "incorrect": 2, "accuracy": 50.0}
    quant = next(c for c in p["aptitude"]["categories"] if c["id"] == "quant")
    assert quant["attempted"] == 4 and quant["accuracy"] == 50.0
    assert p["topics"][0]["topic"] == "percentages"
    assert p["is_new_account"] is False
    assert any("Quiz on Percentages" in a["text"] for a in p["recent_activity"])
