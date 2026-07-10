from api import get_battle_log
from classifier import classify_battle

PLAYER_TAG = "#YUPPPVY8Y"

battles = get_battle_log(PLAYER_TAG)

category_counts = {}

for battle in battles:

    battle_type = battle.get("type", "Unknown")

    game_mode = (
        battle.get("gameMode", {})
        .get("name", "Unknown")
    )

    deck_selection = battle.get(
        "deckSelection",
        "Unknown"
    )

    category = classify_battle(battle)

    category_counts[category] = (
        category_counts.get(category, 0) + 1
    )

    print(
        f"type: {battle_type}"
        f" | gameMode: {game_mode}"
        f" | deckSelection: {deck_selection}"
        f" | category: {category}"
    )


print("\nCATEGORY SUMMARY")

for category, count in category_counts.items():
    print(f"{category}: {count}")