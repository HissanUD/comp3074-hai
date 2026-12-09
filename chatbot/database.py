# The chatbot's storage (SQLite, Lab 0): creates the tables (decision 33), loads the catalogue and fixed outfits from
# their CSV files, and saves and reads the user's name, clothing preference, profile scores and saved outfits.

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import sqlite3
import os
import csv
from collections import defaultdict


# ---------------------------------------------------------------------------
# Database location
# ---------------------------------------------------------------------------
# The folder this file is in, so the database is always at chatbot/user_data/database.db wherever the bot is run from.
this_path = os.path.dirname(__file__)

# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------
# Used by every function in this file: creates the user_data folder and every table if they don't exist yet,
# so it's safe to call before any read or write.
def create_tables():
    os.makedirs(f'{this_path}/user_data', exist_ok=True)
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    # The catalogue: one row per item. Dress codes and weathers are in their own link tables (one row per
    # item and value), because an item can suit several of each.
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
    # The wedding, funeral and graduation outfits, in a menswear and a womenswear version.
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
    # The user: one row with the name (empty if the preference was saved first) and the clothing preference.
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS user
        (
            id INTEGER PRIMARY KEY,
            name TEXT,
            clothing_preference TEXT            
            )'''
        )
    # Saved outfits: one row per outfit, and one row per item in saved_outfit_items, linked by outfit_id.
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
    # A score per item type, for learning likes and dislikes later. Not written to yet.
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS profile
        (
            item_type TEXT NOT NULL,
            score INTEGER DEFAULT 0                
            )'''
    )
    connection.commit()
    connection.close()

# ---------------------------------------------------------------------------
# Loading the CSVs
# ---------------------------------------------------------------------------
# Used by setup_database(): fills the catalogue tables from data/catalogue.csv at every start.
def load_catalogue():
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    # The catalogue tables are emptied first, so they're rebuilt fresh from the CSV and rows are never duplicated.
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
        # The row number is used as the item's id.
        for item_id, row in enumerate(reader):
            cursor.execute(
                '''INSERT INTO ITEMS VALUES (?, ?, ?, ?, ?)
                ''',
                (item_id, row['name'], row['type'], row['colour'], row['clothing'])
            )
            # A cell like "casual|smart casual" holds several values; each becomes its own row in the link table.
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


# Used by setup_database(): fills the fixed_outfits table from data/fixed_outfits.csv at every start.
def load_fixed_outfits():
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    # The table is emptied first, so it's rebuilt fresh from the CSV and rows are never duplicated.
    cursor.execute(
            '''DELETE FROM FIXED_OUTFITS
            '''
        )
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


# Used by main() at start-up: loads the catalogue and the fixed outfits from their CSV files.
def setup_database():
    load_catalogue()
    load_fixed_outfits()


# ---------------------------------------------------------------------------
# The user: name and clothing preference
# ---------------------------------------------------------------------------
# Used by the identity, help and small talk handlers: returns the saved name, or None if there isn't one yet.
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
    if row:
        return row[0]
    else:
        return None


# Used by set_name_handler() and ask_for_name(): saves the user's name.
def save_user_name(name):
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
            '''SELECT ID FROM USER WHERE ID = 1
            '''
        )
    row = cursor.fetchone()
    # The name and the preference share one row: insert it the first time, otherwise update only the name,
    # so the saved preference isn't lost.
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

# Used by the outfit task: returns the saved clothing preference, or None if there isn't one yet.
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
    if row:
        return row[0]
    else:
        return None


# Used by fill_details(): saves the clothing preference, so the bot remembers it next time.
def save_clothing_preference(preference):
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
            '''SELECT ID FROM USER WHERE ID = 1
            '''
        )
    row = cursor.fetchone()
    # Same as save_user_name(): insert the row the first time, otherwise update only the preference.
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


# ---------------------------------------------------------------------------
# Catalogue and fixed outfits
# ---------------------------------------------------------------------------
# Used by suggest_outfit(), the swap and the saved-outfit filters: returns every catalogue item as a dictionary.
def get_catalogue():
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    # An item can have several dress codes and weathers (decision 33), so they're grouped by item id first (Lab 1).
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


# Used by suggest_outfit(): returns the fixed outfit for an occasion and version as (slot, item) pairs.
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


# ---------------------------------------------------------------------------
# Profile scores
# ---------------------------------------------------------------------------
# Used by suggest_outfit() and the swap: returns the score of each item type (decision 30), all 0 for now (decision 35).
def get_profile_scores():
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
            '''SELECT ITEM_TYPE, SCORE FROM PROFILE
            '''
        )
    # defaultdict(int), so a type with no score gets 0 instead of an error.
    scores = defaultdict(int)
    for item_type, score in cursor.fetchall():
        scores[item_type] = score
    connection.close()
    return scores


# ---------------------------------------------------------------------------
# Saved outfits
# ---------------------------------------------------------------------------
# Used by save_outfit() in chatbot.py: saves the outfit and its items in the two saved-outfit tables (decision 33).
def save_outfit(occasion, weather, outfit):
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
            '''INSERT INTO SAVED_OUTFITS (OCCASION, WEATHER_LEVEL) VALUES (?, ?)
            ''',
            (occasion, weather)
        )
    # The id of the outfit just added, so each item can be linked to it.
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


# Used by the saved-outfit handlers: returns every saved outfit with its items, newest first.
def get_saved_outfits():
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    # The items grouped by outfit id as {slot: item} (Lab 1).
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


# Used by confirm_delete_state(): deletes a saved outfit, its items first, as they point to the outfit (decision 33).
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