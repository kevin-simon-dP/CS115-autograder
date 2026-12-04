"""Build the summary report written at the root of the output folder."""

from __future__ import annotations

import html
from datetime import datetime
from pathlib import Path

MARKDEEP_URL = "https://morgan3d.github.io/markdeep/latest/markdeep.min.js?"


def build_summary(
    submissions: Path,
    expected: Path,
    out_dir: Path,
    matched: list[str],
    review: list[tuple[str, str]],
    processed: int,
) -> str:
    """Return the contents of summary.txt."""
    lines = [
        "Autograder summary",
        "==================",
        f"Generated : {datetime.now():%Y-%m-%d %H:%M:%S}",
        f"Submissions: {submissions}",
        f"Expected  : {expected}",
        f"Output    : {out_dir}",
        f"Graded    : {processed} submission(s)",
        f"Matched   : {len(matched)}",
        f"Review    : {len(review)}",
        "",
        "MATCHED EXACTLY (no manual review needed)",
        "-----------------------------------------",
    ]
    lines.extend(f"  {name}" for name in sorted(matched))
    if not matched:
        lines.append("  (none)")

    lines.extend(
        [
            "",
            "NEEDS MANUAL REVIEW",
            "-------------------",
        ]
    )
    lines.extend(f"  {name}  -  {reason}" for name, reason in sorted(review))
    if not review:
        lines.append("  (none)")

    lines.append("")
    return "\n".join(lines)


def build_score_summary(submissions: Path, rubric: Path, out_dir: Path, results: list) -> str:
    lines = [
        "Rubric grading summary",
        "======================",
        f"Generated  : {datetime.now():%Y-%m-%d %H:%M:%S}",
        f"Submissions: {submissions}",
        f"Rubric     : {rubric}",
        f"Output     : {out_dir}",
        f"Students   : {len(results)}",
    ]
    for r in sorted(results, key=lambda s: s.name):
        lines += ["", r.name, "-" * len(r.name)]
        if r.report is None:
            lines.append("  not graded")
            lines += [f"  - {reason}" for reason in r.reasons]
            continue
        rep = r.report
        lines.append(f"  auto score: {rep.auto_earned():g}/{rep.auto_points():g}")
        lines.append(f"  penalty:    {f'-{rep.penalty:g}' if rep.penalty else 'none'}")
        lines.append("")
        issues = _issues(rep)
        if issues:
            lines.append("  issues:")
            for position, issue in enumerate(issues):
                if position:
                    lines.append("")
                head, *rest = issue.splitlines()
                lines.append(f"    - {head}")
                lines.extend(f"      {text}" for text in rest)
        else:
            lines.append("  issues:     none")
    lines.append("")
    return "\n".join(lines)


def build_summary_markdown(
    submissions: Path,
    expected: Path,
    out_dir: Path,
    matched: list[str],
    review: list[tuple[str, str]],
    processed: int,
) -> str:
    """Markdown version of :func:`build_summary`, for Markdeep."""
    lines = [
        "# Autograder summary",
        "",
        "| Field | Value |",
        "| --- | --- |",
        f"| Generated | {_md(f'{datetime.now():%Y-%m-%d %H:%M:%S}')} |",
        f"| Submissions | `{_md(submissions)}` |",
        f"| Expected | `{_md(expected)}` |",
        f"| Output | `{_md(out_dir)}` |",
        f"| Graded | {processed} submission(s) |",
        f"| Matched | {len(matched)} |",
        f"| Review | {len(review)} |",
        "",
        "## Matched exactly",
        "",
    ]
    lines.extend(f"- {_md(name)}" for name in sorted(matched))
    if not matched:
        lines.append("None.")
    lines += ["", "## Needs manual review", ""]
    lines.extend(f"- **{_md(name)}** - {_md(reason)}" for name, reason in sorted(review))
    if not review:
        lines.append("None.")
    lines.append("")
    return "\n".join(lines)


def build_score_summary_markdown(
    submissions: Path, rubric: Path, out_dir: Path, results: list
) -> str:
    """Markdown version of :func:`build_score_summary`, for Markdeep."""
    lines = [
        "# Rubric grading summary",
        "",
        "| Field | Value |",
        "| --- | --- |",
        f"| Generated | {_md(f'{datetime.now():%Y-%m-%d %H:%M:%S}')} |",
        f"| Submissions | `{_md(submissions)}` |",
        f"| Rubric | `{_md(rubric)}` |",
        f"| Output | `{_md(out_dir)}` |",
        f"| Students | {len(results)} |",
        "",
    ]
    for r in sorted(results, key=lambda s: s.name):
        lines += [f"## {_md(r.name)}", ""]
        if r.report is None:
            lines += ["**Not graded.**", ""]
            lines.extend(f"- {_md(reason)}" for reason in r.reasons)
            lines.append("")
            continue
        rep = r.report
        lines += [
            f"**Auto score:** {rep.auto_earned():g}/{rep.auto_points():g}  ",
            f"**Penalty:** {f'-{rep.penalty:g}' if rep.penalty else 'none'}",
            "",
        ]
        issues = _issues(rep)
        if not issues:
            lines += ["No issues.", ""]
            continue
        lines += ["**Issues**", ""]
        for issue in issues:
            head, *rest = issue.splitlines()
            lines.append(f"- {_md(head)}")
            lines.append("")
            if rest:
                lines.append("  ````")
                lines.extend(f"  {line}" for line in rest)
                lines.append("  ````")
                lines.append("")
    return "\n".join(lines)


def markdeep_document(title: str, markdown: str) -> str:
    """Wrap Markdown in a self-rendering Markdeep HTML document."""
    return (
        "<!DOCTYPE html>\n"
        '<meta charset="utf-8">\n'
        f"<title>{_md(title)}</title>\n"
        "<style>\n"
        "  body { max-width: 60em; margin: 2em auto; padding: 0 1em; }\n"
        "  table { border-collapse: collapse; }\n"
        "  th, td { border: 1px solid #ccc; padding: 0.25em 0.6em; text-align: left; }\n"
        "</style>\n\n"
        f"{markdown}\n\n"
        f'<script src="{MARKDEEP_URL}" charset="utf-8"></script>\n'
    )


def _issues(rep) -> list[str]:
    issues = [note.splitlines()[0] for note in rep.notes]
    for line in rep.lines:
        if line.earned is not None and line.earned < line.points:
            lost = line.points - line.earned
            head = f"{line.fn}: {line.label} (-{lost:g})"
            detail = _detail(line.note)
            if len(detail) == 1:
                head += " - " + detail[0]
            elif detail:
                # Multi-line failures (expected/actual pairs) start on a new
                # line so each test case is visually separate.
                head += "\n" + "\n".join(detail)
            issues.append(head)
    return issues


def _detail(note: str, limit: int = 4) -> list[str]:
    """A few meaningful lines from a line note, for summary context.

    Case notes start with "test case:"; show the first failing case in full
    and count the rest. Diff notes alternate "missing expected output" and
    "closest actual", so keeping the first few lines keeps each pair together.
    """
    lines = [text.strip() for text in note.splitlines() if text.strip()]
    if not lines:
        return []
    if lines[0].startswith("test case:"):
        keep = [lines[0]]
        for text in lines[1:]:
            if text.startswith("test case:"):
                break
            keep.append(text)
        count = sum(1 for text in lines if text.startswith("test case:"))
        extra = 0
        for text in lines:
            if text.startswith("... and ") and text.endswith(" more"):
                try:
                    extra = int(text[len("... and "):].split(" ", 1)[0])
                except ValueError:
                    pass
        remaining = count - 1 + extra
        if remaining > 0:
            keep.append(f"... and {remaining} more failing case(s)")
        return [_shorten(text) for text in keep]
    return [_shorten(text) for text in lines[:limit]]


def _shorten(text: str, limit: int = 500) -> str:
    return text if len(text) <= limit else text[:limit] + "..."


def _md(value) -> str:
    """Escape text for use in the Markdeep document."""
    return html.escape(str(value), quote=False)
