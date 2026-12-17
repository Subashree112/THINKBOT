def ask(client, auth, message, **extra):
    r = client.post("/api/tutor/ask", headers=auth, json={"message": message, **extra})
    assert r.status_code == 200, r.text
    return r.json()["data"]


def test_tutor_is_honest_about_being_rule_based(client, auth):
    d = ask(client, auth, "explain percentages")
    assert d["engine"] == "rule_based"
    assert "not a live AI model" in d["disclaimer"]


def test_aptitude_explanation(client, auth):
    d = ask(client, auth, "Can you explain profit and loss?")
    assert d["matched"] == "aptitude" and d["topic"] == "profit-loss"
    assert "Profit" in d["reply"]


def test_programming_concept_with_language(client, auth):
    d = ask(client, auth, "How does a for loop work in Java?")
    assert d["matched"] == "concept" and "for (int i" in d["reply"]
    d = ask(client, auth, "what is a loop", language="python")
    assert "range(" in d["reply"]  # uses the language from the page context


def test_error_explanation(client, auth):
    d = ask(client, auth, "I get IndexError: list index out of range")
    assert d["matched"] == "error" and "Index out of range" in d["reply"]
    d = ask(client, auth, "my program shows segmentation fault")
    assert "Segmentation fault" in d["reply"]


def test_calculator_and_percent_of(client, auth):
    assert "= 36" in ask(client, auth, "what is 15% of 240")["reply"]
    assert ask(client, auth, "calculate (12 + 8) * 3")["reply"].endswith("= 60")


def test_calculator_is_safe(client, auth):
    d = ask(client, auth, "__import__('os').system('echo hi')")
    assert d["matched"] != "calculator"
    d = ask(client, auth, "9**9**9")
    assert d["matched"] != "calculator"  # refused as too large; it must not hang or crash


def test_recommendation_for_new_user(client, auth):
    d = ask(client, auth, "What should I study next?")
    assert d["matched"] == "recommendation" and "just getting started" in d["reply"]


def test_fallback_is_honest(client, auth):
    d = ask(client, auth, "zzzz qqqq")
    assert d["matched"] == "fallback" and "could not match" in d["reply"]


def test_greeting_and_history(client, auth):
    assert ask(client, auth, "hello")["matched"] == "greeting"
    h = client.get("/api/tutor/history", headers=auth).json()["data"]
    assert len(h["items"]) == 1 and h["items"][0]["message"] == "hello"


def test_tutor_validation(client, auth):
    assert client.post("/api/tutor/ask", headers=auth, json={"message": "   "}).status_code == 422
    assert client.post("/api/tutor/ask", headers=auth, json={"message": "hi", "language": "ruby"}).status_code == 422
    assert client.post("/api/tutor/ask", json={"message": "hi"}).status_code == 401


def test_every_suggestion_the_tutor_offers_gets_a_real_answer(client, auth):
    """Suggestion chips are buttons, so each one must lead to a useful reply (never the fallback)."""
    seen, queue = set(), ["hello", "explain percentages", "How does a for loop work in Java?",
                          "I got an IndexError", "what is 15% of 240", "What should I study next?",
                          "calculate 2+3", "explain operators", "zzzz qqqq"]
    while queue:
        message = queue.pop()
        d = ask(client, auth, message)
        for s in d["suggestions"]:
            if s not in seen:
                seen.add(s)
                reply = ask(client, auth, s)
                assert reply["matched"] != "fallback", f"suggestion {s!r} leads to the fallback reply"
