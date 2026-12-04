#!/usr/bin/env python3
"""Grade student submissions with a rubric.

Typical usage:
    uv run autograder.py --submissions "$SUB" --rubric Grader/rubrics/final.py
    uv run autograder.py --submissions "$SUB" --rubric "$RUBRIC" --out results --markdeep

For every immediate subdirectory of the submissions folder, the script:
  * locates a single entry point inside it: a .ipynb notebook (preferred when
    present, even alongside helper .py modules) or a lone .py file
    (flags ambiguous dirs for review),
  * turns a notebook into an equivalent plain-Python script (see notebook.py),
  * runs the rubric in a subprocess with a timeout (see Grader/),
  * writes <out>/<student dir>_graded/score.txt and, for notebooks,
    notebook.txt and extracted.py,
  * writes error.txt when the notebook could not be read or graded.

A summary.txt at the root of <out> lists every student and their issues;
--markdeep also writes summary.md.html.

Supporting modules:
  * discovery.py - student naming and entry-point discovery,
  * notebook.py  - turning .ipynb files into plain Python scripts,
  * summary.py   - building summary.txt and summary.md.html,
  * Grader/ - rubric checks, harness, and scoring.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

from discovery import display_name, find_notebooks, find_py_files
from notebook import NotebookError, NotebookScript, build_notebook_script
from summary import (
    build_score_summary,
    build_score_summary_markdown,
    markdeep_document,
)

# The rubric grader lives in its own folder; make its modules importable.
sys.path.append(str(Path(__file__).resolve().parent / "Grader"))
from grader import HarnessResult, Report, run_harness, score  # noqa: E402
from rubric import Rubric, load_spec  # noqa: E402


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Grade student submissions with a rubric.",
    )
    parser.add_argument(
        "--submissions",
        type=Path,
        required=True,
        help="Folder containing one directory per student",
    )
    parser.add_argument(
        "--rubric",
        type=Path,
        required=True,
        help="Rubric file that defines the checks",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output folder (default: '<submissions> - graded')",
    )
    parser.add_argument(
        "--markdeep",
        action="store_true",
        help="Also write summary.md.html, a Markdeep-rendered summary",
    )
    parser.add_argument(
        "--case-insensitive",
        action="store_true",
        help="Lowercase expected and actual values before comparing",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=10.0,
        help="Per-submission timeout in seconds (default: %(default)s)",
    )
    parser.add_argument(
        "--python",
        default=sys.executable,
        help="Python interpreter used to run submissions (default: current interpreter)",
    )
    return parser.parse_args(argv)


@dataclass
class GradedSubmission:
    """Outcome of grading one student.

    ``report`` is set when the submission could be graded; otherwise
    ``reasons`` explains why it was skipped.
    """

    name: str
    reasons: list[str] = field(default_factory=list)
    report: Report | None = None


def grade_student(
    student_dir: Path,
    args: argparse.Namespace,
    out_dir: Path,
    rubric: Rubric,
) -> GradedSubmission:
    """Grade a single student directory, writing artifacts under ``out_dir``."""
    name = display_name(student_dir.name)
    graded_dir = out_dir / f"{student_dir.name}_graded"
    if graded_dir.exists():
        shutil.rmtree(graded_dir)
    graded_dir.mkdir(parents=True, exist_ok=True)

    notebooks = find_notebooks(student_dir)
    py_files = find_py_files(student_dir)

    notebook_script: NotebookScript | None = None
    extra_pythonpath: Path | None = None
    run_cwd: Path | None = None

    if len(notebooks) > 1:
        listing = ", ".join(p.name for p in notebooks)
        (graded_dir / "error.txt").write_text(
            f"Multiple notebooks found; not run automatically:\n{listing}\n",
            encoding="utf-8",
        )
        return GradedSubmission(name, [f"multiple notebooks ({listing})"])

    if notebooks:
        # A notebook is the entry point even when helper .py modules sit
        # next to it; notebooks routinely import sibling files.
        notebook_path = notebooks[0]
        try:
            notebook_script = build_notebook_script(notebook_path)
        except NotebookError as exc:
            (graded_dir / "error.txt").write_text(
                f"notebook: {notebook_path}\n{exc}\n", encoding="utf-8"
            )
            # Still produce a score.txt: every rubric line is 0, and the note
            # explains why nothing could be run.
            result = HarnessResult(
                load_error=f"notebook could not be prepared: {exc}"
            )
            report = score(
                rubric,
                result,
                source="",
                file_name=notebook_path.name,
                student_name=name,
                case_insensitive=args.case_insensitive,
            )
            (graded_dir / "score.txt").write_text(report.text(), encoding="utf-8")
            return GradedSubmission(name, report.review_reasons(), report=report)
        script_path = graded_dir / "extracted.py"
        script_path.write_text(notebook_script.code, encoding="utf-8")
        (graded_dir / "notebook.txt").write_text(
            notebook_script.describe(notebook_path.name), encoding="utf-8"
        )
        # Run from the submission dir so relative data paths and sibling
        # imports behave the way they do inside Jupyter.
        run_cwd = student_dir
        extra_pythonpath = student_dir
    elif not py_files:
        (graded_dir / "error.txt").write_text(
            "No .py or .ipynb file found in submission.\n", encoding="utf-8"
        )
        return GradedSubmission(name, ["no .py or .ipynb file found"])
    elif len(py_files) > 1:
        listing = ", ".join(p.name for p in py_files)
        (graded_dir / "error.txt").write_text(
            f"Multiple .py files found; not run automatically:\n{listing}\n",
            encoding="utf-8",
        )
        return GradedSubmission(name, [f"multiple .py files ({listing})"])
    else:
        script_path = py_files[0]

    return grade_with_rubric(
        name,
        graded_dir,
        script_path,
        submitted=notebooks[0] if notebooks else script_path,
        cwd=run_cwd,
        extra_pythonpath=extra_pythonpath,
        rubric=rubric,
        args=args,
    )


def grade_with_rubric(
    name: str,
    graded_dir: Path,
    script_path: Path,
    *,
    submitted: Path,
    cwd: Path | None,
    extra_pythonpath: Path | None,
    rubric: Rubric,
    args: argparse.Namespace,
) -> GradedSubmission:
    """Grade one student by running the rubric against their submission."""
    result = run_harness(
        script_path,
        args.rubric,
        rubric,
        args.python,
        args.timeout,
        cwd=cwd,
        extra_pythonpath=extra_pythonpath,
        case_insensitive=args.case_insensitive,
    )
    report = score(
        rubric,
        result,
        source=script_path.read_text(encoding="utf-8", errors="replace"),
        file_name=submitted.name,
        student_name=name,
        case_insensitive=args.case_insensitive,
    )
    (graded_dir / "score.txt").write_text(report.text(), encoding="utf-8")
    if result.harness_error:
        (graded_dir / "error.txt").write_text(result.harness_error, encoding="utf-8")
    return GradedSubmission(name, report.review_reasons(), report=report)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    submissions = args.submissions.resolve()
    args.rubric = args.rubric.resolve()

    if not submissions.is_dir():
        print(f"error: submissions folder not found: {submissions}", file=sys.stderr)
        return 2
    if not args.rubric.is_file():
        print(f"error: rubric file not found: {args.rubric}", file=sys.stderr)
        return 2
    rubric = load_spec(args.rubric)

    out_dir = args.out
    if out_dir is None:
        out_dir = submissions.parent / f"{submissions.name} - graded"
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    scored: list[GradedSubmission] = []

    students = sorted(
        child
        for child in submissions.iterdir()
        if child.is_dir()
        and not child.name.startswith(".")
        and child.resolve() != out_dir
    )

    for student_dir in students:
        result = grade_student(student_dir, args, out_dir, rubric)
        scored.append(result)
        if result.report is None:
            print(f"[SKIP] {result.name}: {result.reasons[0]}")
            continue
        r = result.report
        tag = "SCORED|ERR" if r.errored else "SCORED"
        print(f"[{tag}] {result.name}: auto {r.auto_earned():g}/{r.auto_points():g}"
              + (f", penalty -{r.penalty:g}" if r.penalty else ""))

    summary_path = out_dir / "summary.txt"
    summary_path.write_text(
        build_score_summary(submissions, args.rubric, out_dir, scored),
        encoding="utf-8",
    )
    markdeep_path = out_dir / "summary.md.html"
    if args.markdeep:
        markdown = build_score_summary_markdown(
            submissions, args.rubric, out_dir, scored
        )
        markdeep_path.write_text(
            markdeep_document("Rubric grading summary", markdown),
            encoding="utf-8",
        )

    print()
    print(f"Scored: {sum(1 for s in scored if s.report)}  |  "
          f"Skipped: {sum(1 for s in scored if not s.report)}")
    print(f"Summary written to {summary_path}")
    if args.markdeep:
        print(f"Markdeep summary written to {markdeep_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
