# AI DISCLOSURE
The docs in this file are AI written. They are included here to provide some references to a few
last second features added to the autograder to support some additional requirements.

# Non-function checks (variables, printed output)
Rubric lines are not limited to function return values:

- `kind="diff"` checks the notebook's stdout against `expected`.
- `kind="expr"` evaluates `expr` in the student's namespace after the notebook
  runs and compares the value with `expected`.
- `compare="printed"` (with `kind="cases"`) compares the stdout captured while
  calling the function.

```python
from rubric import Format, Function, Question

SECTIONS = [
    Question("Q5.a", [
        Format("prints the gallery name and Open/Closed", 1, kind="diff",
               expected="The gallery 'Pixel & Paint Gallery' is Open"),
    ]),
    Function("check_divisible_in_list", params=2, checks=[
        Format("prints both lists", 2.5, compare="printed",
               cases=[((5, 17), "The original list of numbers is [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]\n"
                                 "The list of numbers divisible by 7 are [7, 14]")]),
    ]),
]
```

# Cell-by-cell grading
Notebooks are executed one code cell at a time. If a cell raises, the error is
recorded and the remaining cells still run, so later independent questions are
graded normally. `score.txt` lists every failing cell at the top (cell number,
first line of its code, and the exception). A cell that hangs still ends the
run because Python cannot interrupt it safely, but output from the cells that
already completed is kept and the report names the cell that timed out.
Syntax errors are handled the same way: the cell is kept, the harness reports
it, and the remaining cells are still graded. A notebook that cannot be read
at all (for example invalid JSON) still gets a `score.txt` at 0 with the
reason, instead of being skipped silently.
On the console, a submission whose notebook had a cell error, a timed-out cell,
a test call that raised or timed out, or an expression that raised is tagged
`[SCORED|ERR]` (otherwise `[SCORED]`) so it can be singled out for inspection.

# Markdeep summary
Pass `--markdeep` to also write `summary.md.html` next to `summary.txt`. It is
a self-rendering Markdeep document of the same summary, for both rubric mode
and the default diff mode.

# Case-insensitive grading
Pass `--case-insensitive` to lowercase both the expected and actual values
before comparing. It applies to diff text, printed output, and value compares
(`eq`, `typeEq`, `subset`, `in`), including strings nested in lists and dicts.
Displayed output keeps the student's original casing.
