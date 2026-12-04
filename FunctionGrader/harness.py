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
import sys
from pathlib import Path

from matching import match
from rubric import load_spec

_OUT = sys.stdout

# Bound the student stdout we ship to the grader.  Exam output is tiny; this is
# only a guard against a runaway print loop.
MAX_OUTPUT = 200_000


def emit(record: dict) -> None:
    _OUT.write(json.dumps(record) + "\n")
    _OUT.flush()


def trunc(value, limit: int = 200) -> str:
    text = repr(value)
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
def matchesOutput(
    got,
    expected,
    compare: str,
    *,
    printed: str = "",
    tolerance: float | None = None,
    mode: str = "contains",
) -> bool:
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
        return match(printed, expected, mode=mode).ok
    raise ValueError(f"unknown compare mode in rubric: {compare!r}")


def run_expr_checks(rubric, ns: dict) -> None:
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
                )
                else "fail"
            )
            record["got"] = trunc(got)
        record["printed"] = printed.getvalue()[:500]
        emit(record)


def main() -> None:
    script = Path(sys.argv[1])
    rubric = load_spec(Path(sys.argv[2]))
    start = int(sys.argv[3])

    builtins.input = lambda *args, **kwargs: ""

    # 1. run student's script, keeping the stdout it produced for diff checks
    ns: dict = {"__name__": "__student__", "__file__": str(script)}
    captured = io.StringIO()
    try:
        source = script.read_text(encoding="utf-8")
        with contextlib.redirect_stdout(captured):
            exec(compile(source, str(script), "exec"), ns)
    except BaseException as exc:
        emit({"event": "load_error", "error": f"{type(exc).__name__}: {exc}"})

    text = captured.getvalue()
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
        run_expr_checks(rubric, ns)

    # 4. run all test cases
    for index, fn, check, args, expected in rubric.cases():
        if index < start:
            continue
        record = {"event": "case", "i": index, "fn": fn.name,
                  "args": trunc(args), "expected": trunc(expected)}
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
                )
                else "fail"
            )
            record["got"] = trunc(got)
        record["printed"] = printed.getvalue()[:500]
        emit(record)


if __name__ == "__main__":
    main()
