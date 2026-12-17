"""ThinkBot Tutor.

The tutor talks to the rest of the app through the small `TutorEngine` interface.
Today the only engine is `RuleBasedTutor` (hand-written content + keyword matching,
free, no API key). To add a real AI model later, write another class with the same
`reply()` method, then switch to it in `get_tutor_engine()`. Keys must stay on the
backend (see .env.example). The reply always says which engine produced it, so the
tutor never pretends a rule-based answer came from a live AI model.
"""
from __future__ import annotations

import ast
import operator
import re
from dataclasses import dataclass, field
from typing import Protocol

from ..content.aptitude_topics import TOPICS
from ..content.tutor_kb import (
    APTITUDE_KEYWORDS,
    CONCEPTS,
    ERRORS,
    GREETINGS,
    LANGUAGE_KEYWORDS,
    LANGUAGE_NAMES,
    STUDY_TIPS,
)

DISCLAIMER = (
    "I am ThinkBot's built-in rule-based tutor. My answers are written in advance and "
    "matched by keywords. I am not a live AI model, so I can miss unusual questions."
)


@dataclass
class TutorContext:
    language: str | None = None  # python | java | c | cpp
    topic: str | None = None  # topic or lesson slug the student is viewing
    weak_topics: list[str] = field(default_factory=list)  # titles, weakest first
    lessons_done: int = 0
    attempted: int = 0


@dataclass
class TutorReply:
    reply: str
    topic: str | None
    suggestions: list[str]
    engine: str = "rule_based"
    matched: str = "fallback"  # greeting | error | aptitude | concept | calculator | recommendation | fallback
    disclaimer: str = DISCLAIMER


class TutorEngine(Protocol):
    name: str

    def reply(self, message: str, context: TutorContext) -> TutorReply: ...


# ------------------------------------------------------------------- safe calculator
_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
}


def _eval(node):
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        value = _eval(node.operand)
        return -value if isinstance(node.op, ast.USub) else value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        left, right = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow) and (abs(right) > 100 or abs(left) > 1e6):
            raise ValueError("too large")
        return _OPS[type(node.op)](left, right)
    raise ValueError("unsupported")


def safe_calculate(expression: str) -> float | int | None:
    """Evaluate plain arithmetic only. Anything else returns None."""
    if len(expression) > 80 or not re.fullmatch(r"[\d\s+\-*/().%^]+", expression):
        return None
    cleaned = expression.replace("^", "**")
    if "%" in cleaned:
        # '%' is treated as the remainder operator only when between numbers
        pass
    try:
        result = _eval(ast.parse(cleaned.strip(), mode="eval"))
    except (ValueError, SyntaxError, ZeroDivisionError, OverflowError, RecursionError):
        return None
    if isinstance(result, float):
        result = round(result, 6)
    return result


def _format_number(value) -> str:
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


# ------------------------------------------------------------------------- engine
def _contains(text: str, keyword: str) -> bool:
    if len(keyword) <= 3 and keyword.isalpha():
        return re.search(rf"\b{re.escape(keyword)}\b", text) is not None
    return keyword in text


class RuleBasedTutor:
    name = "rule_based"

    # -- language detection
    def detect_language(self, text: str, context: TutorContext) -> str | None:
        padded = f" {text} "
        for lang in ("cpp", "python", "java", "c"):
            if any(k in padded for k in LANGUAGE_KEYWORDS[lang]):
                return lang
        return context.language

    # -- public entry point
    def reply(self, message: str, context: TutorContext) -> TutorReply:
        text = " ".join(message.lower().split())

        for handler in (
            self._greeting,
            self._calculator,
            self._recommendation,
            self._error,
            self._aptitude,
            self._concept,
            self._context_topic,
        ):
            result = handler(text, context)
            if result is not None:
                return result
        return self._fallback(context)

    # -- handlers
    def _greeting(self, text: str, ctx: TutorContext):
        words = text.split()
        if words and len(words) <= 4 and any(text.startswith(g) for g in GREETINGS):
            return TutorReply(
                "Hello! I am the ThinkBot Tutor. Ask me about an aptitude topic (for example 'explain percentages'), "
                "a programming idea ('how does a for loop work in Java?'), or paste an error message and I will explain it.",
                None,
                ["Explain percentages", "How does a loop work in Python?", "What should I study next?"],
                matched="greeting",
            )
        return None

    def _calculator(self, text: str, ctx: TutorContext):
        m = re.search(r"(\d+(?:\.\d+)?)\s*%\s*of\s*(\d+(?:\.\d+)?)", text)
        if m:
            pct, number = float(m.group(1)), float(m.group(2))
            value = round(pct / 100 * number, 6)
            return TutorReply(
                f"{_format_number(pct)}% of {_format_number(number)} = ({_format_number(pct)} / 100) x {_format_number(number)} = {_format_number(value)}.",
                "percentages",
                ["Explain percentages", "What should I study next?"],
                matched="calculator",
            )
        expr = re.sub(r"^(what is|what's|calculate|compute|solve|find)\s+", "", text).rstrip("?= ").strip()
        if re.search(r"\d", expr) and re.search(r"[+\-*/^]", expr):
            result = safe_calculate(expr)
            if result is not None:
                return TutorReply(
                    f"{expr} = {_format_number(result)}",
                    None,
                    ["Explain operators", "What should I study next?"],
                    matched="calculator",
                )
        return None

    def _recommendation(self, text: str, ctx: TutorContext):
        triggers = ["what should i study", "what to study", "recommend", "suggest", "where do i start",
                    "what next", "weak", "improve", "study plan", "how to prepare"]
        if not any(t in text for t in triggers):
            return None
        lines = []
        if ctx.attempted == 0 and ctx.lessons_done == 0:
            lines.append(
                "You are just getting started, so here is a simple first week: (1) read one Quantitative lesson and take its quiz, "
                "(2) complete the first Programming lesson in the language you want to learn, (3) try one Debugging Lab exercise."
            )
        else:
            if ctx.weak_topics:
                lines.append("Your weakest topics right now are: " + ", ".join(ctx.weak_topics[:3]) + ". Revisit their lesson notes and retry the quiz.")
            else:
                lines.append("You are doing well. Keep your streak going with a new topic or a timed mock test.")
            lines.append(f"You have completed {ctx.lessons_done} programming lesson(s) and attempted {ctx.attempted} question(s) so far.")
        lines.append("Tip: " + STUDY_TIPS[(ctx.attempted + ctx.lessons_done) % len(STUDY_TIPS)])
        return TutorReply(
            "\n\n".join(lines),
            None,
            ["Explain percentages", "How do loops work?", "I got a SyntaxError"],
            matched="recommendation",
        )

    def _error(self, text: str, ctx: TutorContext):
        for pattern, title, explanation, fix in ERRORS:
            if re.search(pattern, text):
                return TutorReply(
                    f"**{title}**\n\n{explanation}\n\nHow to fix it: {fix}\n\n"
                    "If you paste the exact error line and your code, I can only match the error type; I cannot run or read your whole program.",
                    "debugging",
                    ["Explain loops", "Explain functions", "What should I study next?"],
                    matched="error",
                )
        return None

    def _aptitude(self, text: str, ctx: TutorContext):
        best_slug, best_score = None, 0
        for topic in TOPICS:
            score = 0
            keywords = [topic["title"].lower(), topic["slug"].replace("-", " ")] + APTITUDE_KEYWORDS.get(topic["slug"], [])
            for kw in keywords:
                if _contains(text, kw):
                    score += len(kw)
            if score > best_score:
                best_slug, best_score = topic["slug"], score
        if best_slug is None or best_score < 4:
            return None
        topic = next(t for t in TOPICS if t["slug"] == best_slug)
        points = "\n".join(f"- {p}" for p in topic["key_points"])
        example = topic["examples"][0]
        return TutorReply(
            f"**{topic['title']}**\n\n{topic['summary']}\n\nKey ideas:\n{points}\n\n"
            f"Example: {example['question']}\n{example['solution']}\n\n"
            "Open this topic in Aptitude Academy to try the practice quiz.",
            best_slug,
            ["Explain averages", "What should I study next?"],
            matched="aptitude",
        )

    def _concept(self, text: str, ctx: TutorContext):
        best_key, best_score = None, 0
        for key, concept in CONCEPTS.items():
            score = sum(len(k) for k in concept["keywords"] if _contains(text, k.strip()) )
            if score > best_score:
                best_key, best_score = key, score
        if best_key is None or best_score < 3:
            return None
        return self._concept_reply(best_key, self.detect_language(text, ctx))

    def _concept_reply(self, key: str, language: str | None) -> TutorReply:
        concept = CONCEPTS[key]
        snippets = concept["snippets"]
        if language and language not in snippets:
            note = f"\n\n(Note: {LANGUAGE_NAMES[language]} has no direct equivalent here.)"
            language = None
        else:
            note = ""
        lang = language or ("python" if "python" in snippets else next(iter(snippets)))
        reply = (
            f"**{concept['title']}**\n\n{concept['explain']}\n\n"
            f"Here is a small {LANGUAGE_NAMES[lang]} example:\n```\n{snippets[lang]}\n```{note}"
        )
        if language is None and len(snippets) > 1:
            others = ", ".join(LANGUAGE_NAMES[k] for k in snippets if k != lang)
            reply += f"\n\nAsk again and mention a language ({others}) to see it in that language."
        return TutorReply(
            reply, key,
            ["Explain functions", "Explain arrays and lists", "What should I study next?"],
            matched="concept",
        )

    def _context_topic(self, text: str, ctx: TutorContext):
        """Short follow-ups like 'explain this' use the page the student is on."""
        if not ctx.topic:
            return None
        if not any(w in text for w in ("this", "explain", "help", "stuck", "confused", "hint")):
            return None
        slug = ctx.topic.lower()
        if slug in CONCEPTS:
            return self._concept_reply(slug, ctx.language)
        mapping = {"intro-syntax": "variables", "variables-types": "variables", "lists": "arrays",
                   "vectors": "arrays", "structs": "oop", "problem-solving": "loops"}
        key = mapping.get(slug) or slug
        if key in CONCEPTS:
            return self._concept_reply(key, ctx.language)
        for topic in TOPICS:
            if topic["slug"] == slug:
                return self._aptitude(topic["title"].lower(), ctx)
        return None

    def _fallback(self, ctx: TutorContext) -> TutorReply:
        return TutorReply(
            "I could not match that to anything I know yet. I can help with:\n"
            "- Aptitude topics (percentages, profit and loss, number series, syllogisms, grammar ...)\n"
            "- Programming ideas in Python, Java, C and C++ (variables, loops, functions, arrays, strings, classes, pointers, recursion)\n"
            "- Common error messages (SyntaxError, IndexError, segmentation fault ...)\n"
            "- Simple arithmetic such as '15% of 240'\n\n"
            "Try rewording with a topic name, or paste the exact error message.",
            None,
            ["Explain percentages", "How do loops work?", "What should I study next?"],
            matched="fallback",
        )


def get_tutor_engine() -> TutorEngine:
    """Pick the tutor engine from settings.

    Only the rule-based engine exists today. If TUTOR_PROVIDER is set to something
    else (for example a future "external" AI engine), we safely fall back.
    """
    return RuleBasedTutor()
