"""Checks the built-in learning content itself: it must be consistent and actually correct."""
import re
import pytest

from run_examples import available, norm, run_code
from app.content import lessons_c, lessons_cpp, lessons_java, lessons_python
from app.content.aptitude_questions import QUESTIONS
from app.content.aptitude_topics import TOPICS
from app.content.debug_exercises import EXERCISES
from app.content.programming_questions import PROGRAMMING_QUESTIONS
from app.services.debug_service import check_submission

LESSON_MODULES = [lessons_python, lessons_java, lessons_c, lessons_cpp]


def test_every_topic_has_questions_and_material():
    assert {t["slug"] for t in TOPICS} == set(QUESTIONS)
    for t in TOPICS:
        assert t["summary"] and t["key_points"] and t["examples"]
        assert len(QUESTIONS[t["slug"]]) >= 4


def test_question_structure():
    banks = list(QUESTIONS.values()) + list(PROGRAMMING_QUESTIONS.values())
    for bank in banks:
        for text, options, answer, explanation in bank:
            assert len(options) == 4 and len(set(options)) == 4, text
            assert 0 <= answer < 4, text
            assert text.strip() and explanation.strip()


def test_question_texts_are_unique():
    for slug, bank in list(QUESTIONS.items()) + list(PROGRAMMING_QUESTIONS.items()):
        texts = [q[0] for q in bank]
        assert len(texts) == len(set(texts)), f"duplicate question text in {slug}"


def test_answer_positions_are_balanced_in_database(client):
    from app.database import SessionLocal
    from app.models import Question
    original = {q[0]: q for bank in list(QUESTIONS.values()) + list(PROGRAMMING_QUESTIONS.values()) for q in bank}
    with SessionLocal() as db:
        rows = db.query(Question).all()
    assert len(rows) == len(original) == 124
    for row in rows:
        text, options, answer, _e = original[row.text]
        assert row.options[row.correct_index] == options[answer], row.text  # right answer preserved
        assert sorted(row.options) == sorted(options)
    positions = [r.correct_index for r in rows]
    for i in range(4):
        assert positions.count(i) >= len(positions) * 0.15, f"too few answers at position {i}"


def test_lesson_structure():
    for mod in LESSON_MODULES:
        slugs = [l["slug"] for l in mod.LESSONS]
        assert len(slugs) == len(set(slugs)) == 10
        for l in mod.LESSONS:
            assert len(l["check_options"]) == 4 and 0 <= l["check_correct_index"] < 4
            assert l["concept"] and l["example_code"] and l["code_explanation"] and l["practice_task"]


@pytest.mark.parametrize("mod", LESSON_MODULES, ids=lambda m: m.LANGUAGE)
def test_lesson_examples_really_produce_their_stated_output(mod):
    if not available(mod.LANGUAGE):
        pytest.skip(f"{mod.LANGUAGE} compiler not installed")
    for l in mod.LESSONS:
        ok, out = run_code(mod.LANGUAGE, l["example_code"])
        assert ok, f"{mod.LANGUAGE}/{l['slug']} failed: {out}"
        assert norm(out) == norm(l["example_output"]), f"{mod.LANGUAGE}/{l['slug']}: got {out!r}"


def test_debug_exercise_rules():
    assert len(EXERCISES) == 20
    for e in EXERCISES:
        tag = f"{e['language']}/{e['slug']}"
        good, _ = check_submission(e["fixed_code"], e["required_patterns"], e["forbidden_patterns"])
        bad, _ = check_submission(e["buggy_code"], e["required_patterns"], e["forbidden_patterns"])
        assert good, f"{tag}: fixed code is rejected"
        assert not bad, f"{tag}: buggy code is accepted"
        for p in e["required_patterns"] + e["forbidden_patterns"]:
            re.compile(p)


# These samples read outside an array or use an unset variable, so the buggy result is unpredictable.
UNDEFINED_BEHAVIOUR = {"c/array-bounds", "cpp/vector-bounds", "cpp/uninitialised"}


@pytest.mark.parametrize("e", EXERCISES, ids=lambda e: f"{e['language']}/{e['slug']}")
def test_debug_exercises_behave_as_described(e):
    if not available(e["language"]):
        pytest.skip("compiler not installed")
    ok, out = run_code(e["language"], e["fixed_code"])
    assert ok, out
    assert norm(out) == norm(e["expected_output"])
    if f"{e['language']}/{e['slug']}" not in UNDEFINED_BEHAVIOUR:
        ok, out = run_code(e["language"], e["buggy_code"])
        assert (not ok) or norm(out) != norm(e["expected_output"]), "the buggy program already works"
