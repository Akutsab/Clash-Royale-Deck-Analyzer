import json

from database import get_connection
from classifier import classify_battle


connection = get_connection()
cursor = connection.cursor()


cursor.execute(
    """
    SELECT
        battle_id,
        raw_battle
    FROM battles
    """
)


battles = cursor.fetchall()

updated_count = 0


for battle in battles:

    raw_battle = json.loads(
        battle["raw_battle"]
    )

    new_category = classify_battle(
        raw_battle
    )

    cursor.execute(
        """
        UPDATE battles

        SET category = ?

        WHERE battle_id = ?
        """,

        (
            new_category,
            battle["battle_id"]
        )
    )

    updated_count += 1


connection.commit()
connection.close()


print(
    "Battles reclassified:",
    updated_count
)