"""Runs harness.py for a student and collects results"""

from __future__ import annotations

import ast
import json
import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from matching import describe_missing, match
from rubric import Rubric

HARNESS = Path(__file__).resolve().parent / "harness.py"


@dataclass
class HarnessResult:
    signatures: dict[str, dict] = field(default_factory=dict)   # fn name -> record
    cases: dict[int, dict] = field(default_factory=dict)        # case index -> record
    exprs: dict[int, dict] = field(default_factory=dict)        # rubric check index -> record
    cell_output: dict[int | None, str] = field(default_factory=dict)   # cell -> stdout
    cell_errors: dict[int | None, str] = field(default_factory=dict)   # cell -> error
    cell_snippets: dict[int | None, str] = field(default_factory=dict)  # cell -> first line
    cell_order: list[int | None] = field(default_factory=list)  # execution order
    started_cells: list[int | None] = field(default_factory=list)  # for hang reports
    output_fallback: str = ""          # aggregate output from older harnesses
    output_truncated: bool = False     # some cell printed more than the harness keeps
    load_error: str | None = None      # notebook preamble raised while loading
    load_timeout: bool = False         # a cell hung before the run finished
    harness_error: str | None = None   # harness itself crashed (stderr tail)
    runs: int = 0

    @property
    def output(self) -> str:
        """stdout from the cells that ran, in execution order."""
        if self.cell_order:
            return "".join(self.cell_output.get(number, "") for number in self.cell_order)
        return self.output_fallback


def build_env(extra_pythonpath: Path | None) -> dict | None:
    if extra_pythonpath is None:
        return None
    env = dict(os.environ)
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = str(extra_pythonpath) + (os.pathsep + existing if existing else "")
    return env


# run grading, restart if a function hangs
def run_harness(
    script: Path,
    rubric_path: Path,
    rubric: Rubric,
    python: str,
    timeout: float,
    cwd: Path | None = None,
    extra_pythonpath: Path | None = None,
    max_restarts: int = 5,
    case_insensitive: bool = False,
) -> HarnessResult:
    script = script.resolve()
    rubric_path = rubric_path.resolve()
    all_cases = rubric.cases()
    env = build_env(extra_pythonpath)
    result = HarnessResult()
    start = 0

    while True:
        result.runs += 1
        # Cell records describe the current run; cases accumulate across restarts.
        result.cell_output.clear()
        result.cell_errors.clear()
        result.cell_snippets.clear()
        result.cell_order.clear()
        result.started_cells.clear()
        result.output_fallback = ""
        result.output_truncated = False
        command = [python, str(HARNESS), str(script), str(rubric_path), str(start)]
        if case_insensitive:
            command.append("--case-insensitive")
        try:
            proc = subprocess.run(
                command,
                cwd=str(cwd or script.parent),
                env=env,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                timeout=timeout,
            )
            stdout, timed_out = proc.stdout, False
            if proc.returncode != 0:
                result.harness_error = proc.stderr.decode("utf-8", "replace")[-1000:]
        except subprocess.TimeoutExpired as exc:
            stdout, timed_out = exc.stdout or b"", True

        # Store every JSON line the harness managed to send.
        loaded = False
        last = start - 1
        for line in stdout.decode("utf-8", "replace").splitlines():
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue  # ignore anything that isn't ours
            event = record.get("event")
            if event == "loaded":
                loaded = True
            elif event == "load_error":
                result.load_error = record["error"]
            elif event == "cell_start":
                number = record.get("cell")
                if number not in result.started_cells:
                    result.started_cells.append(number)
            elif event == "cell":
                number = record.get("cell")
                if number not in result.cell_output:
                    result.cell_order.append(number)
                result.cell_output[number] = record.get("text", "")
                if record.get("truncated"):
                    result.output_truncated = True
                if record.get("error"):
                    result.cell_errors[number] = record["error"]
                    result.cell_snippets[number] = record.get("snippet", "")
                else:
                    result.cell_errors.pop(number, None)
                    result.cell_snippets.pop(number, None)
            elif event == "output":
                result.output_fallback = record.get("text", "")
                if not result.cell_order:
                    result.output_truncated = bool(record.get("truncated"))
            elif event == "signature":
                result.signatures[record["fn"]] = record
            elif event == "expr":
                result.exprs[record["i"]] = record
            elif event == "case":
                result.cases[record["i"]] = record
                last = record["i"]

        if not timed_out:
            break
        if not loaded:
            result.load_timeout = True
            break

        # The case after the last one reported is the one that hung.
        hung = last + 1
        if hung >= len(all_cases):
            break
        _, fn, _, args, expected = all_cases[hung]
        result.cases[hung] = {
            "event": "case", "i": hung, "fn": fn.name,
            "args": repr(args), "expected": repr(expected), "status": "timeout",
        }
        start = hung + 1
        if start >= len(all_cases) or result.runs > max_restarts:
            break

    return result


"""=============== scoring related======================"""


@dataclass
# score per rubric line
class LineScore:
    fn: str
    label: str
    earned: float | None  # None = graded by hand, no automatic points
    points: float
    note: str = ""        # why points were lost, or evidence for manual grading


@dataclass
# score per student
class Report:
    lines: list[LineScore]
    total: float
    penalty: float = 0.0                            # filename penalty, in points
    notes: list[str] = field(default_factory=list)  # whole-submission problems
    errored: bool = False                           # a cell/call raised or timed out

    def auto_earned(self) -> float:
        return sum(line.earned for line in self.lines if line.earned is not None)

    def auto_points(self) -> float:
        return sum(line.points for line in self.lines if line.earned is not None)

    def manual_points(self) -> float:
        return sum(line.points for line in self.lines if line.earned is None)

    def final(self) -> float | None:
        """Final score, or None while manual lines are still ungraded."""
        if self.manual_points():
            return None
        return max(0.0, self.auto_earned() - self.penalty)

    def review_reasons(self) -> list[str]:
        reasons = list(self.notes)
        reasons += [f"{line.fn}: {line.label} (manual)" for line in self.lines if line.earned is None]
        return reasons

    def text(self) -> str:
        out = [f"Auto-graded: {self.auto_earned():g}/{self.auto_points():g}"]
        if self.manual_points():
            out.append(f"Manual:      __/{self.manual_points():g}   (lines marked [ ] below)")
        if self.penalty:
            out.append(f"Penalty:     -{self.penalty:g}")
        final = self.final()
        if final is not None:
            out.append(f"Final:       {final:g}/{self.total:g}")
        else:
            minus = " - penalty" if self.penalty else ""
            out.append(f"Final:       auto + manual{minus}, min 0 (out of {self.total:g})")
        out.append("[+] full   [-] lost points   [ ] grade by hand")
        for note in self.notes:
            out.append(f"!! {note}")
        current = None
        for line in self.lines:
            if line.fn != current:
                out += ["", line.fn]
                current = line.fn
            if line.earned is None:
                out.append(f"  [ ] __/{line.points:g}  {line.label}")
            else:
                mark = "+" if line.earned == line.points else "-"
                out.append(f"  [{mark}] {line.earned:g}/{line.points:g}  {line.label}")
            for detail in line.note.splitlines():
                out.append(f"        {detail}")
        return "\n".join(out) + "\n"


def describe_case(record: dict, compare: str = "eq") -> str:
    """One failed case, with the test case, expected and actual on their own lines."""
    status = record["status"]
    printed = record.get("printed", "")
    labels = ("test case:", "expected:", "actual:", "printed:", "raised:", "result:")
    width = max(len(label) for label in labels)

    def row(label: str, value) -> str:
        return f"{label}{' ' * (width - len(label))} {value}"

    lines = [row("test case:", record["args"])]
    if status == "fail":
        if compare == "printed":
            actual = repr(printed.strip()) if printed.strip() else "(nothing printed)"
        else:
            actual = record["got"]
        lines += [row("expected:", record["expected"]), row("actual:", actual)]
        if compare != "printed" and printed.strip():
            lines.append(row("printed:", repr(printed.strip()[:200])))
    elif status == "error":
        lines.append(row("raised:", record["got"]))
        if printed.strip():
            lines.append(row("printed:", repr(printed.strip()[:200])))
    else:  # timeout / missing / not run
        lines.append(row("result:", status))
    return "\n".join(lines)


# string of student's code for manual grading
def function_source(source: str, name: str) -> str:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return "(could not parse source)"
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            return ast.get_source_segment(source, node) or "(source not available)"
    return "(function not found in source)"


# file name match
def filename_ok(pattern: str, file_name: str, student_name: str) -> bool:
    parts = student_name.split()
    if len(parts) < 2:
        return False
    regex = pattern.format(first=re.escape(parts[0]), last=re.escape(parts[-1]))
    return re.fullmatch(regex, file_name, re.IGNORECASE) is not None


# write result of one row
def score_line(fn, check, index: int, result: HarnessResult, records: list[dict],
               fn_records: list[dict], source: str,
               case_insensitive: bool = False) -> LineScore:
    line = LineScore(fn.name, check.label, 0, check.points)

    if check.kind == "signature":
        sig = result.signatures.get(fn.name, {})
        if not sig.get("found"):
            line.note = "function not found"
        elif sig.get("params") != fn.params:
            line.note = f"takes {sig.get('params')} params, want {fn.params}"
        else:
            line.earned = check.points

    elif check.kind == "cases":
        bad = [r for r in records if r["status"] != "pass"]
        if bad and all(r["status"] == "missing" for r in bad):
            line.note = "function not defined"
        elif bad:
            details = [describe_case(r, check.compare) for r in bad[:3]]
            if len(bad) > 3:
                details.append(f"... and {len(bad) - 3} more")
            line.note = "\n\n".join(details)
        else:
            line.earned = check.points

    elif check.kind == "terminates":
        ran = [r for r in fn_records if r["status"] not in ("missing", "not run")]
        hung = [r for r in ran if r["status"] == "timeout"]
        if not ran:
            line.note = "no cases ran"
        elif hung:
            line.note = "timed out on " + ", ".join(r["args"] for r in hung)
        else:
            line.earned = check.points

    elif check.kind == "diff":
        found = match(
            result.output,
            check.expected,
            mode=check.mode,
            ordered=check.ordered,
            ignore_case=case_insensitive or check.ignore_case,
        )
        if found.ok:
            line.earned = check.points
        else:
            line.note = describe_missing(found)
            if result.output_truncated:
                line.note += "\n(student output was truncated before matching)"

    elif check.kind == "expr":
        record = result.exprs.get(index)
        if record is None:
            line.note = "check did not run (student code did not load)"
        elif record.get("status") == "pass":
            line.earned = check.points
        elif record.get("status") == "error":
            line.note = f"{check.expr} raised {record.get('got')}"
        else:
            line.note = f"{check.expr} -> {record.get('got')}, want {record.get('expected')}"
        if record and record.get("printed"):
            line.note += f"  (printed {record['printed'].strip()[:60]!r})"

    elif check.kind == "manual":   # graded by hand, nothing shown
        line.earned = None

    elif check.kind == "code":     # graded by hand, student's function shown
        line.earned = None
        line.note = function_source(source, fn.name)

    else:
        raise ValueError(f"unknown check kind in rubric: {check.kind!r}")

    return line


def _describe_cell_errors(result: HarnessResult, limit: int = 10) -> str:
    """One note listing the cells that raised, with their first code line."""
    numbers = list(result.cell_errors)
    if numbers == [None]:
        return f"script raised an error: {result.cell_errors[None]}"
    shown = ", ".join(str(number) for number in numbers[:limit])
    if len(numbers) > limit:
        shown += ", ..."
    lines = [
        f"{len(numbers)} notebook cell(s) raised errors "
        f"(remaining cells were still graded): {shown}"
    ]
    for number in numbers[:limit]:
        snippet = result.cell_snippets.get(number, "")
        where = f"cell {number}"
        if snippet:
            where += f" ({snippet})"
        lines.append(f"     {where}: {result.cell_errors[number]}")
    if len(numbers) > limit:
        lines.append(f"     ... and {len(numbers) - limit} more")
    return "\n".join(lines)


# results -> report
def score(rubric: Rubric, result: HarnessResult, *, source: str,
          file_name: str, student_name: str,
          case_insensitive: bool = False) -> Report:
    # Group case results by the rubric line they belong to.
    by_check: dict[int, list[dict]] = {}
    for index, fn, check, args, expected in rubric.cases():
        record = result.cases.get(index) or {
            "status": "not run", "args": repr(args), "expected": repr(expected)}
        by_check.setdefault(id(check), []).append(record)

    lines: list[LineScore] = []
    for fn in rubric.sections:
        fn_records = [r for chk in fn.checks for r in by_check.get(id(chk), [])]
        for index, check in [(i, c) for i, f, c in rubric.checks() if f is fn]:
            lines.append(score_line(fn, check, index, result,
                                    by_check.get(id(check), []),
                                    fn_records, source,
                                    case_insensitive=case_insensitive))

    notes: list[str] = []
    if result.load_error:
        notes.append(f"notebook raised while loading: {result.load_error}")
    if result.load_timeout:
        if result.started_cells:
            number = result.started_cells[-1]
            where = "script" if number is None else f"cell {number}"
            notes.append(f"{where} timed out; later cells were not graded")
        else:
            notes.append("notebook timed out before any cell completed")
    if result.cell_errors:
        notes.append(_describe_cell_errors(result))
    if result.harness_error:
        last = (result.harness_error.strip().splitlines() or ["?"])[-1]
        notes.append(f"harness crashed: {last}")

    penalty = 0.0
    if rubric.filename_pattern:
        if not file_name.lower().endswith(".ipynb"):
            notes.append(f"submitted {file_name}, not a notebook - filename not checked")
        elif not filename_ok(rubric.filename_pattern, file_name, student_name):
            penalty = rubric.filename_penalty * rubric.total()
            parts = student_name.split() or ["?"]
            expected = rubric.filename_pattern.format(first=parts[0], last=parts[-1]).replace("\\", "")
            notes.append(f"filename mismatch - {penalty:g} point penalty\n"
                         f"     got:      {file_name}\n"
                         f"     expected: {expected}")

    errored = bool(
        result.load_error
        or result.load_timeout
        or result.harness_error
        or result.cell_errors
        or any(
            record.get("status") in ("error", "timeout")
            for record in result.cases.values()
        )
        or any(record.get("status") == "error" for record in result.exprs.values())
    )

    return Report(lines, rubric.total(), penalty, notes, errored=errored)


if __name__ == "__main__":
    import sys

    from rubric import load_spec

    here = Path(__file__).resolve().parent
    rubric_path = here / "rubrics" / "functions_1.py"
    rubric = load_spec(rubric_path)
    student = here / sys.argv[1]

    result = run_harness(student, rubric_path, rubric, sys.executable, timeout=3)
    report = score(rubric, result,
                   source=student.read_text(encoding="utf-8"),
                   file_name=student.name,
                   student_name="Test Student")
    print(report.text())
    print("review:", report.review_reasons())
