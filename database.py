
import sqlite3

DATABASE_NAME = "rpg_bot.db"


def initialize_database():
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS characters (
            character_id INTEGER PRIMARY KEY AUTOINCREMENT,
            discord_user_id TEXT NOT NULL,
            character_name TEXT NOT NULL,
            character_class TEXT NOT NULL,
            character_level INTEGER NOT NULL
                CHECK (character_level BETWEEN 1 AND 20)
        )
    """)

    connection.commit()
    connection.close()

def create_character(discord_user_id, name, character_class, level):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO characters (
            discord_user_id,
            character_name,
            character_class,
            character_level
        )
        VALUES (?, ?, ?, ?)
    """, (
        str(discord_user_id),
        name,
        character_class,
        level
    ))

    connection.commit()

    character_id = cursor.lastrowid

    connection.close()

    return character_id


def get_character(discord_user_id, character_id):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            character_id,
            character_name,
            character_class,
            character_level
        FROM characters
        WHERE character_id = ?
          AND discord_user_id = ?
    """, (character_id, str(discord_user_id)))

    character = cursor.fetchone()

    connection.close()

    return character