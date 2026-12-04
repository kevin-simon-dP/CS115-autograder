"""Rubric for Functions(2). Total 20 points."""

from rubric import Format, Function

FILENAME_PATTERN = r"CS 115-Functions-2-{first}_{last}\.ipynb"
FILENAME_PENALTY = 0.5

FUNCTIONS = [
    Function(
        "employee_details",
        params=0,
        checks=[
            Format(
                "name: tuple of 2 strings; employee_num: unique int, 1–100; hours_per_week: list of 5 floats, 0.0–8.0.",
                1.0,
                kind="manual",
            ),
            Format(
                "Filled out the data for 5 employees using 5 dictionary objects.",
                1.0,
                kind="manual",
            ),
            Format(
                "Assigned the 5 objects to a list. List name: employee_details.",
                1.0,
                kind="manual",
            ),
            Format(
                "Copied / wrote the test code at the bottom of the code cell to output the specified output.",
                1.0,
                kind="manual",
            ),
            Format("markdown cell describing function", 1, kind="manual"),
        ],
    ),
    Function(
        "save_to_file",
        params=2,
        checks=[
            Format("defines function with name + 2 params", 0.5, kind="signature"),
            Format(
                "Used the function parameters appropriately to write out the employee_details object to disk. Uses object_to_save and filename (not the global employee_details or a hardcoded filename); file format: JSON.",
                1.0,
                kind="manual",
            ),
            Format(
                "Copied / wrote the test code at the bottom of the code cell to output the specified output.",
                0.5,
                kind="manual",
            ),
            Format("markdown cell describing function", 0.5, kind="manual"),
        ],
    ),
    Function(
        "load_from_file",
        params=1,
        checks=[
            Format("defines function with name + 1 param", 0.5, kind="signature"),
            Format(
                "Read the employee records from the file and returned the appropriate object from the function. Uses filename to load JSON; returns the object.",
                1.0,
                kind="manual",
            ),
            Format(
                "Copied / wrote the test code at the bottom of the code cell to output the specified output.",
                0.5,
                kind="manual",
            ),
            Format("markdown cell describing function", 0.5, kind="manual"),
        ],
    ),
    Function(
        "calculate_weekly_earnings",
        params=2,
        checks=[
            Format(
                "Wrote the function calculate_weekly_earnings. Required name and two parameters.",
                1,
                kind="signature",
            ),
            Format(
                "Defined the hourly wage map. Dictionary: integer employee IDs to float hourly rates. A missing entry for ID 0 is not deducted here; it is covered by the ID 0 fallback item.",
                1,
                kind="manual",
            ),
            Format(
                "Uses employees to process all records and sum each employee's logged hours.",
                1,
                kind="manual",
            ),
            Format(
                "Looks up the hourly rate by employee ID in wage_map (1) and multiplies it by the total hours (1). Uses the wage_map parameter, not the global hourly_wage_map.",
                2,
                kind="manual",
            ),
            Format(
                "Uses the hourly rate for ID 0 in wage_map when an employee ID is missing. A string key '0' is also accepted. Using a rate of 0 (e.g., wage_map.get(id, 0)) does not count.",
                1,
                kind="manual",
            ),
            Format(
                "Copied / wrote the test code at the bottom of the code cell to generate output similar to the specified output. Test code (0.5); name, hours, and wages lines for all employees (0.5 each).",
                2,
                kind="manual",
            ),
            Format(
                "Calculates (0.5) and prints (0.5) total department wages.",
                1,
                kind="manual",
            ),
            Format("markdown cell describing function", 1, kind="manual"),
        ],
    ),
]
