from database import (
    get_connection,
    create_tables
)


# Connect to the existing database
connection = get_connection()

cursor = connection.cursor()


# Delete only the incorrectly created
# Duel-round table
cursor.execute(
    """
    DROP TABLE IF EXISTS duel_round_decks
    """
)


connection.commit()

connection.close()


print(
    "Old Duel table removed successfully."
)


# Recreate the table using the latest
# schema from database.py
create_tables()


print(
    "Updated Duel table created successfully."
)