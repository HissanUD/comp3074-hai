import sqlite3
import os
import csv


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
            item TEXT NOT NULL                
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
    create_tables()
    connection = sqlite3.connect(f'{this_path}/user_data/database.db')
    cursor = connection.cursor()
    cursor.execute(
            '''DELETE FROM FIXED_OUTFITS
            '''
        )
    with open(f'{this_path}/data/fixed_outfits.csv', newline='', encoding='UTF-8') as csv_file:
        reader = csv.DictReader(csv_file)
        for row_id, row in enumerate(reader):
            cursor.execute(
                '''INSERT INTO FIXED_OUTFITS VALUES (?, ?, ?, ?)
                ''',
                (row_id, row['occasion'], row['slot'], row['item'])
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