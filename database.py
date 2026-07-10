import os
import sqlite3


DB_PATH = "data/clash_royale.db"


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_connection():

    os.makedirs(
        "data",
        exist_ok=True
    )

    connection = sqlite3.connect(
        DB_PATH
    )

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    return connection


# --------------------------------------------------
# CREATE DATABASE TABLES
# --------------------------------------------------

def create_tables():

    connection = get_connection()

    cursor = connection.cursor()


    # ----------------------------------------------
    # GENERAL BATTLE INFORMATION
    # ----------------------------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS battles (

            battle_id TEXT PRIMARY KEY,

            battle_time TEXT NOT NULL,

            game_mode TEXT,

            battle_type TEXT,

            deck_selection TEXT,

            category TEXT,

            arena_name TEXT,

            raw_battle TEXT
        )
        """
    )


    # ----------------------------------------------
    # NORMAL BATTLE PLAYER DECKS
    # ----------------------------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS battle_players (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            battle_id TEXT NOT NULL,

            player_tag TEXT NOT NULL,

            player_name TEXT,

            opponent_tag TEXT,

            opponent_name TEXT,

            deck TEXT NOT NULL,

            crowns INTEGER,

            opponent_crowns INTEGER,

            result TEXT,

            side TEXT,

            FOREIGN KEY (
                battle_id
            )

            REFERENCES battles (
                battle_id
            ),

            UNIQUE (
                battle_id,
                player_tag
            )
        )
        """
    )


    # ----------------------------------------------
    # INDIVIDUAL DUEL-ROUND DECKS
    # ----------------------------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS duel_round_decks (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            battle_id TEXT NOT NULL,

            player_tag TEXT NOT NULL,

            player_name TEXT,

            opponent_tag TEXT,

            opponent_name TEXT,

            round_number INTEGER NOT NULL,

            deck TEXT NOT NULL,

            crowns INTEGER DEFAULT 0,

            opponent_crowns INTEGER DEFAULT 0,

            result TEXT,

            side TEXT NOT NULL,

            FOREIGN KEY (
                battle_id
            )

            REFERENCES battles (
                battle_id
            ),

            UNIQUE (
                battle_id,
                player_tag,
                round_number
            )
        )
        """
    )


    # ----------------------------------------------
    # DATABASE INDEXES
    # ----------------------------------------------

    cursor.execute(
        """
        CREATE INDEX IF NOT EXISTS
        idx_battles_category

        ON battles (
            category
        )
        """
    )


    cursor.execute(
        """
        CREATE INDEX IF NOT EXISTS
        idx_battle_players_tag

        ON battle_players (
            player_tag
        )
        """
    )


    cursor.execute(
        """
        CREATE INDEX IF NOT EXISTS
        idx_duel_round_player_tag

        ON duel_round_decks (
            player_tag
        )
        """
    )


    cursor.execute(
        """
        CREATE INDEX IF NOT EXISTS
        idx_duel_round_battle

        ON duel_round_decks (
            battle_id
        )
        """
    )


    connection.commit()

    connection.close()


    print(
        "Database tables created successfully."
    )


# --------------------------------------------------
# RUN DATABASE FILE DIRECTLY
# --------------------------------------------------

if __name__ == "__main__":

    create_tables()