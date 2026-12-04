#!/usr/bin/env python3
"""Regenerate the example Final Exam submissions.

Each submission is the exam notebook from the repo root with a student's
answers filled in.  The "# Test code - DO NOT MODIFY" sections are copied
verbatim from the provided solution notebook, so the generated notebooks differ
only in the answer parts.

Run from anywhere:
    python examples/example-final/generate_submissions.py
"""

from __future__ import annotations

import copy
import json
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_NOTEBOOK = ROOT / "Final Exam- Solutions.ipynb"
SUBMISSIONS = HERE / "cs115f26-a.us-Final - Test"

# Code cells that hold a student answer plus fixed test code.
ANSWER_CELLS = [3, 5, 7, 9, 14, 16, 18, 20, 22, 24, 26, 28]


def src(text: str) -> str:
    return textwrap.dedent(text).strip("\n")


def split_cell(text: str) -> tuple[str, str]:
    """Split an answer cell into (student part, fixed test-code part)."""
    lines = text.splitlines(keepends=True)
    for index, line in enumerate(lines):
        if (
            line.startswith("# ###")
            or line.startswith("# Test code")
            or line.strip() == 'art_id = "A101"'
        ):
            return "".join(lines[:index]).rstrip("\n"), "".join(lines[index:])
    return text.rstrip("\n"), ""


Q1 = src(
    '''
    # Write the Python code in this function
    def convert_lbs_to_kg_gm(lb_value):
        gm = lb_value * 453.59237
        kg = gm // 1000
        gm = gm % 1000
        return kg, gm
    '''
)

Q2 = src(
    '''
    # Write the python function code here
    def check_divisible_in_list( start, end ):
        # Change og_list to the appropriate python list
        og_list = list(range( start, end+1 ))
        print(f" The original list of numbers is {og_list}")
        div_list = []
        # Write code to test for divisibility by 7
        for x in og_list:
            if x % 7 == 0:
                div_list.append(x)

        print(f" The list of numbers divisible by 7 are {div_list}")
    '''
)

Q3 = src(
    '''
    # Create the dictionary here
    world_capitals = {
        "Greece" : "Athens",
        "France" : "Paris",
        "United Kingdom" : "London",
        "Norway" : "Oslo",
        "Japan" : "Tokyo",
        "China" : "Beijing"
    }

    # Write python code to replace 'None' with appropriate python statements
    print(f" The capital of France is {world_capitals.get("France", "Not found.")}")
    print(f" The capital of Norway is {world_capitals.get("Norway", "Not found.")}")
    print(f" The capital of USA is {world_capitals.get("USA", "Not found.")}")
    '''
)

Q4 = src(
    '''
    # Write the function here
    def describe_temperature( temp_float ):
        # Replace 'pass' with your python code
        message = ""
        if temp_float <= 10.0:
            message = "Brrrr... It's freezing"
        elif temp_float <= 30.0:
            message = "This looks like a nice day!"
        elif temp_float <= 38.0:
            message = "This is getting toasty!"
        elif temp_float <= 42.0:
            message = "Whew! This day is HOT!"
        else:
            message = "I am out of here!"

        print(message)
    '''
)

Q5A = src(
    '''
    gallery_name = gallery.get("name", "Unnamed")
    is_open = gallery.get("open", False )
    open_flag = "Open" if is_open else "Closed"
    '''
)

Q5B = src(
    '''
    artwork_id = "A102"
    artworks = gallery.get("artworks", None)
    artwork_data = artworks.get(artwork_id, None)
    artwork_title = artwork_data.get("title", "Not found")
    '''
)

Q5C = src(
    '''
    visitors_today = int(gallery.get("visitors_today", 0 ))
    visitors_today = visitors_today + 1
    '''
)

Q5D = src(
    '''
    artist_list = gallery.get("artists", [])
    artist_list.append("Dev")
    gallery["artists"] = artist_list
    '''
)

Q5E = src(
    '''
    new_artwork = {
        "title": "Red Echo",
        "artist": "Dev",
        "year" : 2024,
        "price" : 520,
        "sold" : False,
        "tags" : [ "abstract", "red" ]
    }

    gallery.get("artworks")["A104"] = new_artwork
    '''
)

Q5F = src(
    '''
    artworks = gallery.get("artworks")
    artworks["A101"]["sold"] = True
    artworks["A101"]["tags"].append("sale")
    '''
)

Q5G = src(
    '''
    def find_all_unsold( artwork_data ):
       for key, value in artwork_data.items():
           if not value.get("sold", False ):
               print(value.get("title"))
    '''
)

Q5H = src(
    '''
    def calc_sold_value( artwork_data ):
        total_sold = 0.0
        for key, value in artwork_data.items():
           if value.get("sold", False ):
               total_sold += value.get("price", 0.00)

        return total_sold
    '''
)

CORRECT = {
    3: Q1,
    5: Q2,
    7: Q3,
    9: Q4,
    14: Q5A,
    16: Q5B,
    18: Q5C,
    20: Q5D,
    22: Q5E,
    24: Q5F,
    26: Q5G,
    28: Q5H,
}

NOT_ATTEMPTED = "# I did not get to this question"

STUDENTS = {
    "FirstName1 MiddleName1 LastName1_35644_assignsubmission_file": {
        "notebook": "CS115-Final-FirstName1_LastName1.ipynb",
        "answers": CORRECT,
        "note": "complete, correct submission",
    },
    "FirstName2 MiddleName2 LastName2_35494_assignsubmission_file": {
        "notebook": "CS115-Final-FirstName2_LastName2.ipynb",
        "answers": {
            **CORRECT,
            # Q3: forgot the trailing period on "Not found."
            7: src(
                '''
                # Create the dictionary here
                world_capitals = {
                    "Greece" : "Athens",
                    "France" : "Paris",
                    "United Kingdom" : "London",
                    "Norway" : "Oslo",
                    "Japan" : "Tokyo",
                    "China" : "Beijing"
                }

                print(f" The capital of France is {world_capitals.get("France", "Not found.")}")
                print(f" The capital of Norway is {world_capitals.get("Norway", "Not found.")}")
                print(f" The capital of USA is {world_capitals.get("USA", "Not found")}")
                '''
            ),
            # Q4: wrong message for temperatures between 38 and 42
            9: src(
                '''
                # Write the function here
                def describe_temperature( temp_float ):
                    message = ""
                    if temp_float <= 10.0:
                        message = "Brrrr... It's freezing"
                    elif temp_float <= 30.0:
                        message = "This looks like a nice day!"
                    elif temp_float <= 38.0:
                        message = "This is getting toasty!"
                    elif temp_float <= 42.0:
                        message = "This is getting toasty!"
                    else:
                        message = "I am out of here!"

                    print(message)
                '''
            ),
            # Q5.d: builds the right printed list but never updates gallery
            20: src(
                '''
                artist_list = gallery.get("artists", []) + ["Dev"]
                '''
            ),
            # Q5.e: only the first of the three listed task groups
            22: src(
                '''
                new_artwork = {
                    "title": "Red Echo",
                    "artist": "Dev",
                    "year": 2024,
                }
                gallery.get("artworks")["A104"] = new_artwork
                '''
            ),
            # Q5.f: marks sold but forgets the tag
            24: src(
                '''
                gallery["artworks"]["A101"]["sold"] = True
                '''
            ),
        },
        "note": "partial variable questions: Q3 period, one Q4 branch, half Q5.e/f",
    },
    "FirstName3 MiddleName3 LastName3_35521_assignsubmission_file": {
        "notebook": "CS115-Final-FirstName3_LastName3.ipynb",
        "answers": {
            **CORRECT,
            # Q5.a: extra debug print (should not break the diff check)
            14: src(
                '''
                gallery_name = gallery.get("name", "Unnamed")
                is_open = gallery.get("open", False )
                open_flag = "Open" if is_open else "Closed"
                print("debug: gallery loaded")
                '''
            ),
            # Q5.c: increments by 2
            18: src(
                '''
                visitors_today = int(gallery.get("visitors_today", 0 ))
                visitors_today = visitors_today + 2
                '''
            ),
            # Q5.e: same data, different key order
            22: src(
                '''
                new_artwork = {
                    "tags": ["abstract", "red"],
                    "sold": False,
                    "price": 520,
                    "year": 2024,
                    "artist": "Dev",
                    "title": "Red Echo",
                }
                gallery.get("artworks")["A104"] = new_artwork
                '''
            ),
        },
        "note": "off-by-one on Q5.c, but a correct (reordered) Q5.e dict",
    },
    "FirstName4 MiddleName4 LastName4_35645_assignsubmission_file": {
        "notebook": "CS115-Final-FirstName4_LastName4.ipynb",
        "answers": {
            **CORRECT,
            18: "# I couldn't get this one to work",
            20: NOT_ATTEMPTED,
            22: NOT_ATTEMPTED,
            24: NOT_ATTEMPTED,
            26: NOT_ATTEMPTED,
            28: NOT_ATTEMPTED,
        },
        "note": "Q5 abandoned after b; the Q5.c test line raises NameError",
    },
    "FirstName5 MiddleName5 LastName5_35646_assignsubmission_file": {
        "notebook": "CS115-Final-FirstName5_LastName5.ipynb",
        "answers": {
            3: "# I did not have time to finish the exam",
            5: NOT_ATTEMPTED,
            7: NOT_ATTEMPTED,
            9: NOT_ATTEMPTED,
            14: NOT_ATTEMPTED,
            16: NOT_ATTEMPTED,
            18: NOT_ATTEMPTED,
            20: NOT_ATTEMPTED,
            22: NOT_ATTEMPTED,
            24: NOT_ATTEMPTED,
            26: NOT_ATTEMPTED,
            28: NOT_ATTEMPTED,
        },
        "note": "empty submission; the first test line raises NameError",
    },
}


def main() -> None:
    base = json.loads(SOURCE_NOTEBOOK.read_text(encoding="utf-8"))
    fixed = {
        number: split_cell("".join(base["cells"][number - 1]["source"]))[1]
        for number in ANSWER_CELLS
    }

    for directory, spec in STUDENTS.items():
        notebook = copy.deepcopy(base)
        for number, answer in spec["answers"].items():
            cell = notebook["cells"][number - 1]
            assert cell["cell_type"] == "code", number
            text = answer.rstrip("\n")
            if fixed[number]:
                text += "\n\n" + fixed[number].rstrip("\n")
            cell["source"] = text.splitlines(keepends=True)
            cell["outputs"] = []
            cell["execution_count"] = None

        out_dir = SUBMISSIONS / directory
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / spec["notebook"]
        out_path.write_text(
            json.dumps(notebook, indent=1, ensure_ascii=False), encoding="utf-8"
        )
        print(f"wrote {out_path.relative_to(HERE)}  ({spec['note']})")


if __name__ == "__main__":
    main()
