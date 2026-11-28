import sqlite3
import os
import csv
from collections import defaultdict


this_path = os.path.dirname(__file__)

def create_tables():
    os.makedirs(f'{this_path}/user_data', exist_ok=True)
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS items
        (
            id INTEGER PRIMARY KEY,
            name TEXT,
            type TEXT NOT NULL,
            colour TEXT,
            clothing TEXT
            )'''
    )
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS item_dress_code
        (
            item_id INTEGER REFERENCES items(id),
            dress_code TEXT NOT NULL                
            )'''
    )
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS item_weathers
        (
            item_id INTEGER REFERENCES items(id),
            weather_level TEXT NOT NULL               
            )'''
        )
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS fixed_outfits
        (
            id INTEGER PRIMARY KEY,
            occasion TEXT NOT NULL,
            slot TEXT NOT NULL,
            item TEXT NOT NULL,
            clothing TEXT NOT NULL
            )'''
        )
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS user
        (
            id INTEGER PRIMARY KEY,
            name TEXT,
            clothing_preference TEXT            
            )'''
        )
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS saved_outfits
        (
            id INTEGER PRIMARY KEY,
            occasion TEXT NOT NULL,
            weather_level TEXT NOT NULL
            )'''
        )
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS saved_outfit_items
        (
            outfit_id INTEGER REFERENCES saved_outfits(id),
            slot TEXT NOT NULL,
            item TEXT NOT NULL               
            )'''
        )
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS profile
        (
            item_type TEXT NOT NULL,
            score INTEGER DEFAULT 0                
            )'''
    )
    connection.commit()
    connection.close()

def load_catalogue():
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
            '''DELETE FROM ITEM_DRESS_CODE
            '''
        )
    cursor.execute(
            '''DELETE FROM ITEM_WEATHERS
            '''
        )
    cursor.execute(
                '''DELETE FROM ITEMS
                '''
            )
    with open(f'{this_path}/data/catalogue.csv', newline='', encoding='UTF-8') as csv_file:
        reader= csv.DictReader(csv_file)
        for item_id, row in enumerate(reader):
            cursor.execute(
                '''INSERT INTO ITEMS VALUES (?, ?, ?, ?, ?)
                ''',
                (item_id, row['name'], row['type'], row['colour'], row['clothing'])
            )
            for code in row['dress_codes'].split('|'):
                cursor.execute(
                    '''INSERT INTO ITEM_DRESS_CODE VALUES (?, ?)
                    ''',
                    (item_id, code)
                )
            for weather in row['weathers'].split('|'):
                cursor.execute(
                    '''INSERT INTO ITEM_WEATHERS VALUES (?, ?)
                    ''',
                    (item_id, weather)
                )
    connection.commit()
    connection.close()


def load_fixed_outfits():
    os.makedirs(f'{this_path}/user_data', exist_ok=True)
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    # The table is rebuilt from the CSV on every start, so it's dropped and created again:
    # a database made before the clothing column was added gets the new column too
    cursor.execute(
            '''DROP TABLE IF EXISTS FIXED_OUTFITS
            '''
        )
    connection.commit()
    create_tables()
    with open(f'{this_path}/data/fixed_outfits.csv', newline='', encoding='UTF-8') as csv_file:
        reader = csv.DictReader(csv_file)
        for row_id, row in enumerate(reader):
            cursor.execute(
                '''INSERT INTO FIXED_OUTFITS VALUES (?, ?, ?, ?, ?)
                ''',
                (row_id, row['occasion'], row['slot'], row['item'], row['clothing'])
            )
    connection.commit()
    connection.close()


def setup_database():
    load_catalogue()
    load_fixed_outfits()


def get_user_name():
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
            '''SELECT NAME FROM USER WHERE ID = 1
            '''
        )
    row = cursor.fetchone()
    connection.close()
    # No row yet means a new user, so there's no name to return.
    # If the row was made by save_clothing_preference first, its name is NULL, which comes back as None
    if row:
        return row[0]
    else:
        return None


def save_user_name(name):
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
            '''SELECT ID FROM USER WHERE ID = 1
            '''
        )
    row = cursor.fetchone()
    # No row yet: add the user's row. Otherwise only change the name, so the clothing preference in the same row is kept
    if row is None:
        cursor.execute(
                '''INSERT INTO USER (ID, NAME) VALUES (1, ?)
                ''',
                (name,)
            )
    else:
        cursor.execute(
                '''UPDATE USER SET NAME = ? WHERE ID = 1
                ''',
                (name,)
            )
    connection.commit()
    connection.close()

def get_clothing_preference():
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
            '''SELECT CLOTHING_PREFERENCE FROM USER WHERE ID = 1
            '''
        )
    row = cursor.fetchone()
    connection.close()
    # No row yet means a new user, so there's no preference to return
    if row:
        return row[0]
    else:
        return None


def save_clothing_preference(preference):
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
            '''SELECT ID FROM USER WHERE ID = 1
            '''
        )
    row = cursor.fetchone()
    # No row yet: add the user's row with only the preference (the name stays NULL until it's given).
    # Otherwise only change the preference, so the name in the same row is kept
    if row is None:
        cursor.execute(
                '''INSERT INTO USER (ID, CLOTHING_PREFERENCE) VALUES (1, ?)
                ''',
                (preference,)
            )
    else:
        cursor.execute(
                '''UPDATE USER SET CLOTHING_PREFERENCE = ? WHERE ID = 1
                ''',
                (preference,)
            )
    connection.commit()
    connection.close()


# Every catalogue item as a dict, with its dress codes and weathers as lists, e.g.
# {'name': 'grey hoodie', 'type': 'hoodie', 'colour': 'grey', 'clothing': 'unisex',
#  'dress_codes': ['casual', ...], 'weathers': ['mild', ...]}
def get_catalogue():
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    # The link tables hold several rows per item, so they're grouped into one list per item id
    dress_codes = defaultdict(list)
    cursor.execute(
            '''SELECT ITEM_ID, DRESS_CODE FROM ITEM_DRESS_CODE
            '''
        )
    for item_id, code in cursor.fetchall():
        dress_codes[item_id].append(code)
    weathers = defaultdict(list)
    cursor.execute(
            '''SELECT ITEM_ID, WEATHER_LEVEL FROM ITEM_WEATHERS
            '''
        )
    for item_id, weather in cursor.fetchall():
        weathers[item_id].append(weather)
    cursor.execute(
            '''SELECT ID, NAME, TYPE, COLOUR, CLOTHING FROM ITEMS ORDER BY ID
            '''
        )
    items = []
    for item_id, name, item_type, colour, clothing in cursor.fetchall():
        items.append({'name': name, 'type': item_type, 'colour': colour, 'clothing': clothing,
                      'dress_codes': dress_codes[item_id], 'weathers': weathers[item_id]})
    connection.close()
    return items


# The fixed outfit for an occasion in one version (menswear or womenswear), as (slot, item) pairs
def get_fixed_outfit(occasion, clothing):
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
            '''SELECT SLOT, ITEM FROM FIXED_OUTFITS WHERE OCCASION = ? AND CLOTHING = ? ORDER BY ID
            ''',
            (occasion, clothing)
        )
    rows = cursor.fetchall()
    connection.close()
    return rows


# The profile score of each item type (likes raise it, dislikes lower it). Types with no row score 0,
# so for a new user every item scores the same
def get_profile_scores():
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
            '''SELECT ITEM_TYPE, SCORE FROM PROFILE
            '''
        )
    scores = defaultdict(int)
    for item_type, score in cursor.fetchall():
        scores[item_type] = score
    connection.close()
    return scores


# Save a finished outfit: one row in saved_outfits, then one row per item in saved_outfit_items (decision 33).
# outfit is a dict of slot -> item name
def save_outfit(occasion, weather, outfit):
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
            '''INSERT INTO SAVED_OUTFITS (OCCASION, WEATHER_LEVEL) VALUES (?, ?)
            ''',
            (occasion, weather)
        )
    # The new outfit has the highest id, so its items are linked to that id
    cursor.execute(
            '''SELECT MAX(ID) FROM SAVED_OUTFITS
            '''
        )
    outfit_id = cursor.fetchone()[0]
    for slot in outfit:
        cursor.execute(
                '''INSERT INTO SAVED_OUTFIT_ITEMS VALUES (?, ?, ?)
                ''',
                (outfit_id, slot, outfit[slot])
            )
    connection.commit()
    connection.close()


# Every saved outfit, newest first, as a dict:
# {'id': 3, 'occasion': 'work', 'weather': 'cold', 'items': {'top': 'white dress shirt', ...}}
def get_saved_outfits():
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    # The items are grouped by outfit id first (same pattern as the link tables in get_catalogue)
    items = defaultdict(dict)
    cursor.execute(
            '''SELECT OUTFIT_ID, SLOT, ITEM FROM SAVED_OUTFIT_ITEMS
            '''
        )
    for outfit_id, slot, item in cursor.fetchall():
        items[outfit_id][slot] = item
    cursor.execute(
            '''SELECT ID, OCCASION, WEATHER_LEVEL FROM SAVED_OUTFITS ORDER BY ID DESC
            '''
        )
    outfits = []
    for outfit_id, occasion, weather in cursor.fetchall():
        outfits.append({'id': outfit_id, 'occasion': occasion, 'weather': weather, 'items': items[outfit_id]})
    connection.close()
    return outfits


# Delete one saved outfit: its items first, then the outfit row, so no items are left without an outfit
def delete_outfit(outfit_id):
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
            '''DELETE FROM SAVED_OUTFIT_ITEMS WHERE OUTFIT_ID = ?
            ''',
            (outfit_id,)
        )
    cursor.execute(
            '''DELETE FROM SAVED_OUTFITS WHERE ID = ?
            ''',
            (outfit_id,)
        )
    connection.commit()
    connection.close()