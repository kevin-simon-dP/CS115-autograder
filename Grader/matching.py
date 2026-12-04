"""Expectation matching shared by the harness and the grader.

Rubric checks can compare text produced by the student (whole-notebook stdout,
the stdout of a single function call, or one cell) against an ``expected``
value.  This module owns the one definition of "matches", so that
``kind="diff"``, ``compare="printed"`` and ``kind="expr"`` all behave the same
way.

Modes
-----
contains : every expected snippet appears in the normalized text, anywhere.
lines    : every expected line appears as a whole normalized line.
exact    : the normalized text equals the normalized expected text.
regex    : every expected snippet is a regular expression matching the text.

Normalization (on by default): strip each line, collapse runs of whitespace,
drop blank lines.  That makes notebook output such as
``" The gallery '...' is Open"`` match an expectation written as
``"The gallery '...' is Open"`` without the rubric author copying indentation.
"""

from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field
from typing import Any

MODES = ("contains", "lines", "exact", "regex")


def normalize_text(
    text: str,
    *,
    ignore_case: bool = False,
    collapse_ws: bool = True,
    strip: bool = True,
) -> str:
    """Normalize line-oriented text for comparison."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    lines: list[str] = []
    for line in normalized:
        if strip:
            line = line.strip()
        if collapse_ws:
            line = " ".join(line.split())
        if not line:
            continue
        if ignore_case:
            line = line.lower()
        lines.append(line)
    return "\n".join(lines)


def expected_snippets(expected: Any) -> list[str]:
    """Turn a rubric ``expected`` value into a list of snippets."""
    if expected is None:
        return []
    if isinstance(expected, str):
        return [expected]
    if isinstance(expected, (list, tuple)):
        return [item if isinstance(item, str) else repr(item) for item in expected]
    return [repr(expected)]


@dataclass
class Match:
    """Outcome of comparing text with an expectation."""

    ok: bool
    missing: list[str] = field(default_factory=list)
    closest: list[tuple[str, str]] = field(default_factory=list)  # (expected, actual)
    detail: str = ""


def _with_closest(missing: list[str], hay_lines: list[str]) -> Match:
    closest: list[tuple[str, str]] = []
    for item in missing:
        hits = difflib.get_close_matches(item, hay_lines, n=1, cutoff=0.6)
        if hits:
            closest.append((item, hits[0]))
    return Match(not missing, missing, closest)


def match(
    text: str,
    expected: Any,
    *,
    mode: str = "contains",
    ordered: bool = False,
    ignore_case: bool = False,
    collapse_ws: bool = True,
) -> Match:
    """Compare ``text`` with ``expected`` under ``mode``."""
    snippets = expected_snippets(expected)
    if not snippets:
        return Match(False, ["<no expected output defined>"])

    haystack = normalize_text(
        text, ignore_case=ignore_case, collapse_ws=collapse_ws
    )
    hay_lines = haystack.split("\n") if haystack else []

    if mode == "contains":
        missing: list[str] = []
        position = 0
        for snippet in snippets:
            needle = normalize_text(
                snippet, ignore_case=ignore_case, collapse_ws=collapse_ws
            )
            if not needle:
                missing.append(snippet)
                continue
            found = haystack.find(needle, position if ordered else 0)
            if found < 0:
                missing.append(needle)
            elif ordered:
                position = found + len(needle)
        return _with_closest(missing, hay_lines)

    if mode == "lines":
        wanted: list[str] = []
        for snippet in snippets:
            wanted.extend(
                normalize_text(
                    snippet, ignore_case=ignore_case, collapse_ws=collapse_ws
                ).split("\n")
            )
        missing = []
        position = 0
        for line in wanted:
            if not line:
                continue
            window = hay_lines[position:] if ordered else hay_lines
            try:
                found = window.index(line)
            except ValueError:
                missing.append(line)
            else:
                if ordered:
                    position += found + 1
        return _with_closest(missing, hay_lines)

    if mode == "exact":
        want = normalize_text(
            "\n".join(snippets), ignore_case=ignore_case, collapse_ws=collapse_ws
        )
        if want == haystack:
            return Match(True)
        diff = "\n".join(
            difflib.unified_diff(
                want.split("\n"),
                haystack.split("\n"),
                fromfile="expected",
                tofile="student output",
                lineterm="",
            )
        )
        return Match(False, [want], [], diff)

    if mode == "regex":
        flags = re.MULTILINE | (re.IGNORECASE if ignore_case else 0)
        missing = []
        for snippet in snippets:
            try:
                if re.search(snippet, haystack, flags) is None:
                    missing.append(snippet)
            except re.error:
                missing.append(f"invalid regex: {snippet}")
        return _with_closest(missing, hay_lines)

    raise ValueError(f"unknown match mode: {mode!r}")


def describe_missing(result: Match, max_items: int = 3) -> str:
    """Human-readable explanation for a failed match.

    Each missing expectation starts on its own line, immediately followed by
    the closest line the student actually produced, so the pair reads as one
    test case and the expected text is not repeated in the "closest" label.
    """
    if result.detail:
        return result.detail
    closest = dict(result.closest)
    expected_label = "missing expected output:"
    actual_label = "closest actual:"
    actual_pad = " " * (len(expected_label) - len(actual_label))
    lines: list[str] = []
    for item in result.missing[:max_items]:
        lines.append(f"{expected_label} {item!r}")
        actual = closest.get(item)
        if actual is not None:
            lines.append(f"{actual_label}{actual_pad} {actual!r}")
    if len(result.missing) > max_items:
        lines.append(f"... and {len(result.missing) - max_items} more")
    return "\n".join(lines) or "output does not match expectation"
