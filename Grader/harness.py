"""
loads a student script, call its functions, report JSON lines
python harness.py <student_script> <rubric_file> <start_index>
"""
from __future__ import annotations

import builtins
import contextlib
import copy
import inspect
import io
import json
import re
import sys
from pathlib import Path

from matching import match
from rubric import load_spec

_OUT = sys.stdout

# Bound the student stdout we ship to the grader.  Exam output is tiny; this is
# only a guard against a runaway print loop.
MAX_OUTPUT = 200_000

# notebook.py marks each code cell with "# %% [cell N]" in the extracted script.
_CELL_MARKER = re.compile(r"^# %% \[cell (\d+)\]\s*$")
_FUTURE_IMPORT = re.compile(r"^from __future__ import .+$")


def emit(record: dict) -> None:
    _OUT.write(json.dumps(record) + "\n")
    _OUT.flush()


def trunc(value, limit: int = 200) -> str:
    text = repr(value)
    return text if len(text) <= limit else text[:limit] + "..."


def split_cells(source: str) -> tuple[str, list[tuple[int | None, str]]]:
    """Split an extracted notebook script into (preamble, [(cell, code)]).

    ``notebook.py`` writes ``# %% [cell N]`` markers before each code cell.
    Plain ``.py`` submissions have no markers and come back as one unit whose
    cell number is ``None``.
    """
    preamble: list[str] = []
    cells: list[tuple[int, list[str]]] = []
    current: tuple[int, list[str]] | None = None
    for line in source.splitlines(keepends=True):
        marker = _CELL_MARKER.match(line.rstrip("\r\n"))
        if marker:
            if current is not None:
                cells.append(current)
            current = (int(marker.group(1)), [])
        elif current is None:
            preamble.append(line)
        else:
            current[1].append(line)
    if current is not None:
        cells.append(current)
    if not cells:
        return "", [(None, source)]
    return "".join(preamble), [(number, "".join(body)) for number, body in cells]


def future_imports(preamble: str) -> list[str]:
    """The ``from __future__`` lines notebook.py hoisted out of the cells."""
    return [line for line in preamble.splitlines() if _FUTURE_IMPORT.match(line)]


# notebook.py wraps a cell's final expression in this lambda so its repr is
# printed like Jupyter's displayhook.  Strip it when reporting a cell's code.
_DISPLAY_PREFIX = "(lambda __v: None if __v is None else print(repr(__v)))("


def cell_snippet(code: str, limit: int = 80) -> str:
    """First meaningful line of a cell, for error reports."""
    for line in code.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith(_DISPLAY_PREFIX) and stripped.endswith(")"):
            stripped = stripped[len(_DISPLAY_PREFIX):-1].strip()
        return stripped[:limit]
    return ""


def short_error(exc: BaseException, limit: int = 300) -> str:
    text = f"{type(exc).__name__}: {exc}"
    return text if len(text) <= limit else text[:limit] + "..."


def numbersEqual(got, expected, tolerance: float | None) -> bool:
    """Compare numbers (possibly nested in tuples/lists) with a tolerance."""
    if (
        isinstance(expected, (list, tuple))
        and isinstance(got, (list, tuple))
        and not isinstance(got, (str, bytes))
    ):
        return len(got) == len(expected) and all(
            numbersEqual(g, e, tolerance) for g, e in zip(got, expected)
        )
    if isinstance(got, bool) or isinstance(expected, bool):
        return got == expected
    if isinstance(got, (int, float)) and isinstance(expected, (int, float)):
        allowed = 1e-9 if tolerance is None else tolerance
        return abs(got - expected) <= allowed
    return got == expected


def isSubset(got, expected) -> bool:
    """True when every key/value in ``expected`` is present in ``got``."""
    if isinstance(expected, dict):
        if not isinstance(got, dict):
            return False
        return all(key in got and isSubset(got[key], value) for key, value in expected.items())
    if isinstance(expected, (list, tuple)) and not isinstance(expected, (str, bytes)):
        if not isinstance(got, (list, tuple)) or isinstance(got, (str, bytes)):
            return False
        return len(got) == len(expected) and all(
            isSubset(g, e) for g, e in zip(got, expected)
        )
    return got == expected


# return value check
def lowerValue(value):
    """Lowercase strings inside a value, recursively."""
    if isinstance(value, str):
        return value.lower()
    if isinstance(value, list):
        return [lowerValue(item) for item in value]
    if isinstance(value, tuple):
        return tuple(lowerValue(item) for item in value)
    if isinstance(value, dict):
        return {lowerValue(key): lowerValue(item) for key, item in value.items()}
    if isinstance(value, (set, frozenset)):
        return type(value)(lowerValue(item) for item in value)
    return value


def matchesOutput(
    got,
    expected,
    compare: str,
    *,
    printed: str = "",
    tolerance: float | None = None,
    mode: str = "contains",
    ignore_case: bool = False,
) -> bool:
    if ignore_case:
        got = lowerValue(got)
        expected = lowerValue(expected)
    if compare == "eq":
        return got == expected
    if compare == "typeEq":
        return type(got) is type(expected) and got == expected
    if compare == "bool":
        return got is not None and bool(got) == bool(expected)
    if compare == "float":
        return numbersEqual(got, expected, tolerance)
    if compare == "subset":
        return isSubset(got, expected)
    if compare == "in":
        try:
            return expected in got
        except TypeError:
            return False
    if compare == "printed":
        return match(printed, expected, mode=mode, ignore_case=ignore_case).ok
    raise ValueError(f"unknown compare mode in rubric: {compare!r}")


def run_expr_checks(rubric, ns: dict, case_insensitive: bool = False) -> None:
    """Evaluate ``kind="expr"`` lines in the student's namespace."""
    for index, fn, check in rubric.checks():
        if check.kind != "expr":
            continue
        record = {
            "event": "expr",
            "i": index,
            "fn": fn.name,
            "expr": check.expr,
            "expected": trunc(check.expected),
        }
        printed = io.StringIO()
        try:
            with contextlib.redirect_stdout(printed):
                got = eval(compile(check.expr, f"<rubric expr {index}>", "eval"), ns)
        except BaseException as exc:  # student code may raise anything
            record["status"] = "error"
            record["got"] = f"{type(exc).__name__}: {exc}"
        else:
            record["status"] = (
                "pass"
                if matchesOutput(
                    got,
                    check.expected,
                    check.compare,
                    tolerance=check.tolerance,
                    mode=check.mode,
                    ignore_case=case_insensitive or check.ignore_case,
                )
                else "fail"
            )
            record["got"] = trunc(got, 500)
        record["printed"] = printed.getvalue()[:500]
        emit(record)


def main() -> None:
    script = Path(sys.argv[1])
    rubric = load_spec(Path(sys.argv[2]))
    start = int(sys.argv[3])

    builtins.input = lambda *args, **kwargs: ""
    case_insensitive = "--case-insensitive" in sys.argv[4:]

    # 1. run the student's script one cell at a time, keeping the stdout each
    # cell produced for diff checks.  A failing cell is recorded and the run
    # continues, so later independent questions can still be graded.  A cell
    # that hangs still stops the run (Python cannot interrupt it safely), but
    # output from the cells that already completed is kept.
    ns: dict = {"__name__": "__student__", "__file__": str(script)}
    source = script.read_text(encoding="utf-8")
    preamble, cells = split_cells(source)
    futures = future_imports(preamble)

    if preamble.strip():
        try:
            exec(compile(preamble, str(script), "exec"), ns)
        except BaseException as exc:
            emit({"event": "load_error", "error": short_error(exc)})

    pieces: list[str] = []
    for number, code in cells:
        emit({"event": "cell_start", "cell": number})
        captured = io.StringIO()
        error = None
        filename = str(script) if number is None else f"{script}:cell {number}"
        cell_source = "\n".join([*futures, code]) if futures else code
        try:
            with contextlib.redirect_stdout(captured):
                exec(compile(cell_source, filename, "exec"), ns)
        except BaseException as exc:
            error = short_error(exc)
        text = captured.getvalue()
        pieces.append(text)
        emit(
            {
                "event": "cell",
                "cell": number,
                "text": text[:MAX_OUTPUT],
                "truncated": len(text) > MAX_OUTPUT,
                "error": error,
                "snippet": cell_snippet(code),
            }
        )

    text = "".join(pieces)
    emit(
        {
            "event": "output",
            "text": text[:MAX_OUTPUT],
            "truncated": len(text) > MAX_OUTPUT,
            "length": len(text),
        }
    )
    emit({"event": "loaded"})

    # 2. function signatures check
    if start == 0:
        for fn in rubric.functions:
            if not any(check.kind == "signature" for check in fn.checks):
                continue  # Question sections have no function to introspect
            obj = ns.get(fn.name)
            params = None
            if callable(obj):
                try:
                    params = len(inspect.signature(obj).parameters)
                except (TypeError, ValueError):
                    pass
            emit({"event": "signature", "fn": fn.name,
                  "found": callable(obj), "params": params})

        # 3. namespace checks (variables, not calls).  Only on the first run:
        # rubric expressions are expected to be read-only, and re-evaluating
        # them on a restart could mutate the student's state before the
        # remaining function cases are called.
        run_expr_checks(rubric, ns, case_insensitive)

    # 4. run all test cases
    for index, fn, check, args, expected in rubric.cases():
        if index < start:
            continue
        record = {"event": "case", "i": index, "fn": fn.name,
                  "args": trunc(args), "expected": trunc(expected, 500)}
        obj = ns.get(fn.name)
        if not callable(obj):
            record["status"] = "missing"
            emit(record)
            continue

        printed = io.StringIO()
        call_args = copy.deepcopy(args)
        if not isinstance(call_args, tuple):
            call_args = (call_args,)  # cases=[(8, "msg")] means one argument
        try:
            with contextlib.redirect_stdout(printed):
                got = obj(*call_args)
        except BaseException as exc:
            record["status"] = "error"
            record["got"] = f"{type(exc).__name__}: {exc}"
        else:
            record["status"] = (
                "pass"
                if matchesOutput(
                    got,
                    expected,
                    check.compare,
                    printed=printed.getvalue(),
                    tolerance=check.tolerance,
                    mode=check.mode,
                    ignore_case=case_insensitive or check.ignore_case,
                )
                else "fail"
            )
            record["got"] = trunc(got, 500)
        record["printed"] = printed.getvalue()[:500]
        emit(record)


if __name__ == "__main__":
    main()
