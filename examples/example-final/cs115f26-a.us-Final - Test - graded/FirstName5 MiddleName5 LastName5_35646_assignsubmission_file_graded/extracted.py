# Extracted from notebook: FirstName5.LastName5-CS 115 Final Exam.ipynb

# %% [cell 3]
weight = 5
kilos, grams = convert_lbs_to_kg_gm(weight)
(lambda __v: None if __v is None else print(repr(__v)))(print(f'{weight} lbs is {kilos} kg and {grams:5.2f} grams'))

# %% [cell 5]
check_divisible_in_list(10, 63)
(lambda __v: None if __v is None else print(repr(__v)))(check_divisible_in_list(5, 17))

# %% [cell 7]
# I did not get to this question

# %% [cell 9]
describe_temperature(8)
describe_temperature(50)
describe_temperature(39.5)
describe_temperature(23.71)
(lambda __v: None if __v is None else print(repr(__v)))(describe_temperature(17.48))

# %% [cell 11]
gallery = {
    "name": "Pixel & Paint Gallery",
    "open": True,
    "visitors_today": 128,
    "artists": ["Ana", "Ben", "Chloe"],
    "artworks": {
        "A101": {
            "title": "Blue Dawn",
            "artist": "Ana",
            "year": 2021,
            "price": 450,
            "sold": False,
            "tags": ["landscape", "blue"],
        },
        "A102": {
            "title": "City Pulse",
            "artist": "Ben",
            "year": 2023,
            "price": 700,
            "sold": True,
            "tags": ["urban", "night"],
        },
        "A103": {
            "title": "Quiet Garden",
            "artist": "Chloe",
            "year": 2020,
            "price": 300,
            "sold": False,
            "tags": ["landscape", "green"],
        },
    },
}

# %% [cell 14]
(lambda __v: None if __v is None else print(repr(__v)))(print(f" The gallery '{gallery_name}' is {open_flag}"))

# %% [cell 16]
(lambda __v: None if __v is None else print(repr(__v)))(print(f" The artwork '{artwork_id}' has title '{artwork_title}'"))

# %% [cell 18]
(lambda __v: None if __v is None else print(repr(__v)))(print(f' The new count of visitors is {visitors_today}'))

# %% [cell 20]
(lambda __v: None if __v is None else print(repr(__v)))(print(f' The list of artists after addition is {artist_list}'))

# %% [cell 22]
print(' New artwork added to the list:')
(lambda __v: None if __v is None else print(repr(__v)))(print(gallery.get('artworks').get('A104')))

# %% [cell 24]
art_id = 'A101'
(lambda __v: None if __v is None else print(repr(__v)))(print(f" Check the details for artwork '{art_id}': {gallery.get('artworks').get(art_id)}"))

# %% [cell 26]
print(' Here are all the unsold artworks:')
(lambda __v: None if __v is None else print(repr(__v)))(find_all_unsold(gallery.get('artworks')))

# %% [cell 28]
(lambda __v: None if __v is None else print(repr(__v)))(print(f" The total amount of sold artworks is: {calc_sold_value(gallery.get('artworks'))}"))

