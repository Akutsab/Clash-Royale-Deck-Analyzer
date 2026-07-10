from database import get_connection

connection = get_connection()
cursor = connection.cursor()

cursor.execute("SELECT COUNT(*) FROM battles")
battle_count = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM battle_players")
player_record_count = cursor.fetchone()[0]

print("Battles stored:", battle_count)
print("Player deck records:", player_record_count)

print("\nBATTLES BY CATEGORY")

cursor.execute("""
    SELECT category, COUNT(*)
    FROM battles
    GROUP BY category
""")

for category, count in cursor.fetchall():
    print(f"{category}: {count}")

print("\nLATEST 5 BATTLES")

cursor.execute("""
    SELECT
        battle_time,
        game_mode,
        battle_type,
        category
    FROM battles
    ORDER BY battle_time DESC
    LIMIT 5
""")

for battle in cursor.fetchall():
    print(
        battle["battle_time"],
        "|",
        battle["game_mode"],
        "|",
        battle["battle_type"],
        "|",
        battle["category"]
    )

connection.close()