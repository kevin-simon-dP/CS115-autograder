"""Rubric for Final. Total 30 points."""

from rubric import Format, Function

FILENAME_PATTERN = r"CS115-Final-{first}_{last}\.ipynb"
FILENAME_PENALTY = 0.0

FUNCTIONS = [
    Function(
        "convert_lbs_to_kg_gm",
        params=1,
        checks=[
            Format(
                "put test description here",
                5,
                compare="float,float",
                cases=[
                    (1, (2.0, 267.96)),
                ],
            ),
        ],
    ),
    Function(
        "check_divisible_in_list",
        params=2,
        checks=[
            Format(
                "put test description here",
                2.5,
                compare="str",
                cases=[
                    ((10,63),
                    '''
                    The original list of numbers is range(10, 63)
                    The list of numbers divisible by 7 are [14, 21, 28, 35, 42, 49, 56, 63]
                    The original list of numbers is range(5, 17)
                    The list of numbers divisible by 7 are [7, 14]
                    '''),
                ],
            ),
            Format(
                "put test description here",
                2.5,
                compare="str",
                cases=[
                    ((5,17),
                    '''
                    The original list of numbers is range(5, 17)
                    The list of numbers divisible by 7 are [7, 14]
                    '''),
                ],
            ),
        ],
    ),
    Function(
        "world_capitals",
        params=0,
        checks=[
            Format("The capital of France is Paris", 1.0, kind="manual"),
            Format("The capital of Norway is Oslo", 1.0, kind="manual"),
            Format("The capital of USA is Not found", 3.0, kind="manual"),
        ],
    ),
    Function(
        "describe_temperature",
        params=1,
        checks=[
            Format(
                "put test description here",
                1,
                compare="str",
                cases=[
                    (8, "Brrrr... It's freezing")),
                ],
            ),

            Format(
                "put test description here",
                1,
                compare="str",
                cases=[
                    (50, "I am out of here!")),
                ],
            ),

            Format(
                "put test description here",
                1,
                compare="str",
                cases=[
                    (39.5, "Whew! This day is HOT!")),
                ],
            ),
            Format(
                "put test description here",
                1,
                compare="str",
                cases=[
                    (23.71, "This looks like a nice day!")),
                ],
            ),
            Format(
                "put test description here",
                1,
                compare="str",
                cases=[
                    (17.48, "This looks like a nice day!")),
                ],
            ),
        ],
    ),
    Function(
        "gallery",
        params=0,
        checks=[
            Format("Print the gallery name and whether it is 'Open' or 'Closed' (1 point)", 1, kind="manual"),
            Format("Print the title of artwork 'A102'. Print 'Not found' if artwork does not exist. (1 point)", 1, kind="manual"),
            Format("Add 1 to visitors_today, then print the new value. (1 point)", 1, kind="manual"),
            Format("Add the artist 'Dev' to the artists list. (1 point)", 1, kind="manual"),
            Format("Add a new artwork 'A104' with these values: title 'Red Echo', artist 'Dev', year 2024", 1, kind="manual"),
            Format("Add a new artwork 'A104' with these values: price 520, sold False", 1, kind="manual"),
            Format("Add a new artwork 'A104' with these values: tags ['abstract', 'red']", 1, kind="manual"),
            Format("Mark artwork 'A101' as sold, and add the tag 'sale' to its tags list. (1 point)", 1, kind="manual"),
            Format("Loop over all artworks and print the title of each unsold one. (1 point)", 1, kind="manual"),
            Format("Calculate the total price of all artworks that are sold (1 point)", 1, kind="manual"),
        ],
    ),
]
