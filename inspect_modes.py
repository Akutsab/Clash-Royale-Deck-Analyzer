from api import get_battle_log

PLAYER_TAG = "#U9UG9UUV0"

battles = get_battle_log(PLAYER_TAG)

unique_modes = set()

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

    unique_modes.add(
        (
            battle_type,
            game_mode,
            deck_selection
        )
    )


print("UNIQUE BATTLE MODES\n")

for battle_type, game_mode, deck_selection in unique_modes:

    print(
        f"type: {battle_type}"
        f" | gameMode: {game_mode}"
        f" | deckSelection: {deck_selection}"
    )