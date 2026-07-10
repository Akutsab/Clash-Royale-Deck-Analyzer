from database import get_connection
from api import clean_player_tag

PLAYER_TAG = "#R0LL28PVP"

PLAYER_TAG = clean_player_tag(PLAYER_TAG)

connection = get_connection()
cursor = connection.cursor()

cursor.execute(
    """
    SELECT
        b.category,
        COUNT(*) AS battle_count
    FROM battle_players bp

    JOIN battles b
    ON bp.battle_id = b.battle_id

    WHERE bp.player_tag = ?

    GROUP BY b.category
    """,
    (PLAYER_TAG,)
)

rows = cursor.fetchall()

print("Checking player:", PLAYER_TAG)

if not rows:
    print("No stored battles found for this player.")
else:
    for row in rows:
        print(
            row["category"],
            ":",
            row["battle_count"]
        )

connection.close()