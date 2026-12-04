"""The rubric base function. Defines which functions to call,
 the args, and worth how many points"""

from __future__ import annotations

import importlib.util
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
# format of a test
class Format:
    """One rubric line.

    ``kind`` selects what is graded:

    * ``cases``     - call a function and compare what it returns (or prints),
    * ``signature`` - the function exists with the expected parameter count,
    * ``terminates``- the function returned instead of hanging,
    * ``diff``      - the notebook's stdout contains ``expected``,
    * ``expr``      - an expression evaluated in the student's namespace
                      matches ``expected``,
    * ``manual``    - graded by hand, nothing shown,
    * ``code``      - graded by hand, the student's function source is shown.

    ``compare`` selects how a value is compared: ``eq``, ``typeEq``, ``bool``,
    ``float`` (with ``tolerance``), ``subset`` (expected dict keys/items must be
    present in the got value), ``in`` (expected is a member of got) or
    ``printed`` (compare the stdout captured while calling the function).
    """

    label: str
    points: float
    kind: str = "cases"  # cases(call fn, all must pass), signature(name + param count), terminates(no timeouts), diff(stdout contains), expr(namespace value), manual(by hand), code(by hand, shows code)
    compare: str = "eq"  # eq (==), typeEq(== typecheck), bool(checks 1/0), float, subset, in, printed
    cases: list[tuple[Any, Any]] = field(default_factory=list)  # [(args, expected)]; args is a tuple of positional args ((10, 5), True), or a single value (8, "msg")

    expected: Any = None  # diff/expr: the expected text, lines or value
    expected_file: Path | None = None  # diff: read ``expected`` from this file
    mode: str = "contains"  # text matching: contains | lines | exact | regex
    ordered: bool = False  # text matching: expected snippets must appear in order
    ignore_case: bool = False
    cell: int | None = None  # reserved: scope a diff check to one notebook cell
    expr: str | None = None  # expr: expression evaluated in the student namespace
    tolerance: float | None = None  # float compare: allowed absolute difference


@dataclass
# function signiture to test
class Function:
    name: str
    params: int | None = None  # None: no parameter count to check
    checks: list[Format] = field(default_factory=list)  # type of checks to perform


@dataclass
# a group of checks that are not about calling a function (variables, prints)
class Question:
    name: str
    checks: list[Format] = field(default_factory=list)


@dataclass
# the whole rubric
class Rubric:
    functions: list[Any]  # Function or Question entries, in report order
    filename_pattern: str | None = None
    filename_penalty: float = 0.0

    @property
    def sections(self) -> list[Any]:
        return self.functions

    def cases(self) -> list[tuple[int, Any, Format, tuple, Any]]:
        out = []
        for fn in self.sections:
            for check in fn.checks:
                if check.kind == "cases":
                    for args, expected in check.cases:
                        out.append((len(out), fn, check, args, expected))
        return out

    def checks(self) -> list[tuple[int, Any, Format]]:
        """Every rubric line with a stable index (used for expr records).

        The index is derived from the rubric file alone, so the harness and the
        grader agree on it even though they load the file in separate processes.
        """
        out = []
        for fn in self.sections:
            for check in fn.checks:
                out.append((len(out), fn, check))
        return out

    def total(self) -> float:
        return sum(check.points for fn in self.sections for check in fn.checks)


def _resolve_expected_files(sections: list[Any], base: Path) -> None:
    for fn in sections:
        for check in fn.checks:
            if check.expected is not None or check.expected_file is None:
                continue
            path = Path(check.expected_file)
            if not path.is_absolute():
                path = base / path
            check.expected = path.read_text(encoding="utf-8")


def load_spec(path: Path) -> Rubric:
    """import a rubric file and build function classes from it"""
    module_spec = importlib.util.spec_from_file_location("grading_rubric", path)
    module = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(module)
    sections = getattr(module, "SECTIONS", None)
    if sections is None:
        sections = getattr(module, "FUNCTIONS", [])
    sections = list(sections)
    _resolve_expected_files(sections, Path(path).resolve().parent)
    return Rubric(
        functions=sections,
        filename_pattern=getattr(module, "FILENAME_PATTERN", None),
        filename_penalty=getattr(module, "FILENAME_PENALTY", 0.0),
    )
