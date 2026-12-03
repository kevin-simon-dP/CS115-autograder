# Extracted from notebook: CS115-Final-FirstName3_LastName3.ipynb

# %% [cell 3]
def convert_lbs_to_kg_gm(lb_value):
    gm = lb_value * 453.59237
    kg = gm // 1000
    gm = gm % 1000
    return (kg, gm)
weight = 5
kilos, grams = convert_lbs_to_kg_gm(weight)
(lambda __v: None if __v is None else print(repr(__v)))(print(f'{weight} lbs is {kilos} kg and {grams:5.2f} grams'))

# %% [cell 5]
def check_divisible_in_list(start, end):
    og_list = list(range(start, end + 1))
    print(f' The original list of numbers is {og_list}')
    div_list = []
    for x in og_list:
        if x % 7 == 0:
            div_list.append(x)
    print(f' The list of numbers divisible by 7 are {div_list}')
check_divisible_in_list(10, 63)
(lambda __v: None if __v is None else print(repr(__v)))(check_divisible_in_list(5, 17))

# %% [cell 7]
world_capitals = {'Greece': 'Athens', 'France': 'Paris', 'United Kingdom': 'London', 'Norway': 'Oslo', 'Japan': 'Tokyo', 'China': 'Beijing'}
print(f" The capital of France is {world_capitals.get('France', 'Not found.')}")
print(f" The capital of Norway is {world_capitals.get('Norway', 'Not found.')}")
(lambda __v: None if __v is None else print(repr(__v)))(print(f" The capital of USA is {world_capitals.get('USA', 'Not found.')}"))

# %% [cell 9]
def describe_temperature(temp_float):
    message = ''
    if temp_float <= 10.0:
        message = "Brrrr... It's freezing"
    elif temp_float <= 30.0:
        message = 'This looks like a nice day!'
    elif temp_float <= 38.0:
        message = 'This is getting toasty!'
    elif temp_float <= 42.0:
        message = 'Whew! This day is HOT!'
    else:
        message = 'I am out of here!'
    print(message)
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
gallery_name = gallery.get('name', 'Unnamed')
is_open = gallery.get('open', False)
open_flag = 'Open' if is_open else 'Closed'
print('debug: gallery loaded')
(lambda __v: None if __v is None else print(repr(__v)))(print(f" The gallery '{gallery_name}' is {open_flag}"))

# %% [cell 16]
artwork_id = 'A102'
artworks = gallery.get('artworks', None)
artwork_data = artworks.get(artwork_id, None)
artwork_title = artwork_data.get('title', 'Not found')
(lambda __v: None if __v is None else print(repr(__v)))(print(f" The artwork '{artwork_id}' has title '{artwork_title}'"))

# %% [cell 18]
visitors_today = int(gallery.get('visitors_today', 0))
visitors_today = visitors_today + 2
(lambda __v: None if __v is None else print(repr(__v)))(print(f' The new count of visitors is {visitors_today}'))

# %% [cell 20]
artist_list = gallery.get('artists', [])
artist_list.append('Dev')
gallery['artists'] = artist_list
(lambda __v: None if __v is None else print(repr(__v)))(print(f' The list of artists after addition is {artist_list}'))

# %% [cell 22]
new_artwork = {'tags': ['abstract', 'red'], 'sold': False, 'price': 520, 'year': 2024, 'artist': 'Dev', 'title': 'Red Echo'}
gallery.get('artworks')['A104'] = new_artwork
print(' New artwork added to the list:')
(lambda __v: None if __v is None else print(repr(__v)))(print(gallery.get('artworks').get('A104')))

# %% [cell 24]
artworks = gallery.get('artworks')
artworks['A101']['sold'] = True
artworks['A101']['tags'].append('sale')
art_id = 'A101'
(lambda __v: None if __v is None else print(repr(__v)))(print(f" Check the details for artwork '{art_id}': {gallery.get('artworks').get(art_id)}"))

# %% [cell 26]
def find_all_unsold(artwork_data):
    for key, value in artwork_data.items():
        if not value.get('sold', False):
            print(value.get('title'))
print(' Here are all the unsold artworks:')
(lambda __v: None if __v is None else print(repr(__v)))(find_all_unsold(gallery.get('artworks')))

# %% [cell 28]
def calc_sold_value(artwork_data):
    total_sold = 0.0
    for key, value in artwork_data.items():
        if value.get('sold', False):
            total_sold += value.get('price', 0.0)
    return total_sold
(lambda __v: None if __v is None else print(repr(__v)))(print(f" The total amount of sold artworks is {calc_sold_value(gallery.get('artworks'))}:"))

