"""Safe validation of debugging answers.

The student's code is only READ as text. It is never compiled, imported or run.
"""
from __future__ import annotations

import re

MAX_CODE_LENGTH = 5000


def normalise_code(code: str) -> str:
    """Make the text easier to compare: unify line endings, trim every line and
    collapse repeated spaces or tabs inside a line. Line breaks are kept."""
    lines = []
    for raw in code.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = re.sub(r"[ \t]+", " ", raw).strip()
        lines.append(line)
    return "\n".join(lines).strip()


def check_submission(code: str, required: list[str], forbidden: list[str]) -> tuple[bool, list[str]]:
    """Return (is_correct, list_of_problems)."""
    text = normalise_code(code)
    problems: list[str] = []
    for pattern in required:
        if not re.search(pattern, text, re.MULTILINE):
            problems.append("The expected fix is not in your code yet.")
            break
    for pattern in forbidden:
        if re.search(pattern, text, re.MULTILINE):
            problems.append("The original mistake is still in your code.")
            break
    return (not problems), problems
