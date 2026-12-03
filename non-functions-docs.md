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
