import sqlite3
import os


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
            name TEXT NOT NULL,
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