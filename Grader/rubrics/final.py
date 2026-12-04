"""Rubric for Final. Total 30 points."""

from rubric import Format, Function, Question

FILENAME_PATTERN = r"{first}.{last}-CS\ 115\ Final\ Exam\.ipynb"
FILENAME_PENALTY = 0.0

SECTIONS = [
    Function(
        "convert_lbs_to_kg_gm",
        params=1,
        checks=[
            Format(
                "converts 5 lbs to 2 kg and 267.96 g",
                5,
                compare="float",
                tolerance=0.01,
                cases=[
                    ((5,), (2.0, 267.96)),
                    ((1,), (0.0, 453.59)),
                ],
            ),
        ],
    ),
    Function(
        "check_divisible_in_list",
        params=2,
        checks=[
            Format(
                "prints both lists for 10..63",
                2.5,
                compare="printed",
                cases=[
                    (
                        (10, 63),
                        "The original list of numbers is [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, "
                        "22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, "
                        "42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63]\n"
                        "The list of numbers divisible by 7 are [14, 21, 28, 35, 42, 49, 56, 63]",
                    ),
                ],
            ),
            Format(
                "prints both lists for 5..17",
                2.5,
                compare="printed",
                cases=[
                    (
                        (5, 17),
                        "The original list of numbers is [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]\n"
                        "The list of numbers divisible by 7 are [7, 14]",
                    ),
                ],
            ),
        ],
    ),
    Question(
        "world_capitals",
        checks=[
            Format(
                "prints the capital of France",
                1,
                kind="diff",
                expected="The capital of France is Paris",
            ),
            Format(
                "prints the capital of Norway",
                1,
                kind="diff",
                expected="The capital of Norway is Oslo",
            ),
            Format(
                "prints 'Not found' for USA",
                3,
                kind="diff",
                expected="The capital of USA is Not found",
            ),
        ],
    ),
    Function(
        "describe_temperature",
        params=1,
        checks=[
            Format(
                "8 -> Brrrr... It's freezing",
                1,
                compare="printed",
                cases=[((8,), "Brrrr... It's freezing")],
            ),
            Format(
                "50 -> I am out of here!",
                1,
                compare="printed",
                cases=[((50,), "I am out of here!")],
            ),
            Format(
                "39.5 -> Whew! This day is HOT!",
                1,
                compare="printed",
                cases=[((39.5,), "Whew! This day is HOT!")],
            ),
            Format(
                "23.71 -> This looks like a nice day!",
                1,
                compare="printed",
                cases=[((23.71,), "This looks like a nice day!")],
            ),
            Format(
                "17.48 -> This looks like a nice day!",
                1,
                compare="printed",
                cases=[((17.48,), "This looks like a nice day!")],
            ),
        ],
    ),
    Question(
        "gallery",
        checks=[
            Format(
                "a. prints the gallery name and Open/Closed",
                1,
                kind="diff",
                expected="The gallery 'Pixel & Paint Gallery' is Open",
            ),
            Format(
                "b. prints the title of artwork A102",
                1,
                kind="diff",
                expected="The artwork 'A102' has title 'City Pulse'",
            ),
            Format(
                "c. prints visitors_today + 1",
                1,
                kind="diff",
                expected="The new count of visitors is 129",
            ),
            Format(
                "d. prints the artists with Dev added",
                1,
                kind="diff",
                expected="The list of artists after addition is ['Ana', 'Ben', 'Chloe', 'Dev']",
            ),
            Format(
                "e1. A104 has title, artist and year",
                1,
                kind="expr",
                compare="subset",
                expr='gallery["artworks"]["A104"]',
                expected={"title": "Red Echo", "artist": "Dev", "year": 2024},
            ),
            Format(
                "e2. A104 has price and sold",
                1,
                kind="expr",
                compare="subset",
                expr='gallery["artworks"]["A104"]',
                expected={"price": 520, "sold": False},
            ),
            Format(
                "e3. A104 has tags",
                1,
                kind="expr",
                compare="subset",
                expr='gallery["artworks"]["A104"]',
                expected={"tags": ["abstract", "red"]},
            ),
            Format(
                "f1. marks A101 as sold (half of f)",
                0.5,
                kind="expr",
                expr='gallery["artworks"]["A101"]["sold"]',
                expected=True,
            ),
            Format(
                "f2. adds the 'sale' tag to A101 (half of f)",
                0.5,
                kind="expr",
                expr='"sale" in gallery["artworks"]["A101"]["tags"]',
                expected=True,
            ),
            Format(
                "g. prints the titles of all unsold artworks",
                1,
                kind="diff",
                # Multi-line "contains" requires these three lines to be
                # adjacent, so an extra (now sold) title fails the check.
                expected="Here are all the unsold artworks:\nQuiet Garden\nRed Echo",
            ),
            Format(
                "h. prints the total price of sold artworks",
                1,
                kind="diff",
                expected="The total amount of sold artworks is: 1150",
            ),
        ],
    ),
]
