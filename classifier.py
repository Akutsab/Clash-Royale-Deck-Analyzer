def classify_battle(battle):

    battle_type = (
        battle.get("type", "")
        .lower()
    )

    game_mode = (
        battle.get("gameMode", {})
        .get("name", "")
        .lower()
    )

    deck_selection = (
        battle.get("deckSelection", "")
        .lower()
    )


    # ------------------------------------------
    # PATH OF LEGENDS / RANKED 1V1
    # ------------------------------------------

    if (
        battle_type == "pathoflegend"
        or game_mode.startswith(
            "ranked1v1_newarena"
        )
    ):
        return "PATH_OF_LEGENDS"


    # ------------------------------------------
    # CLAN WAR DUEL
    # ------------------------------------------

    if (
        battle_type == "riverraceduel"
        or game_mode == "cw_duel_1v1"
    ):
        return "DUEL"


    # ------------------------------------------
    # CLAN WAR 1V1
    # ------------------------------------------

    if (
        battle_type == "riverracepvp"
        or game_mode == "cw_battle_1v1"
    ):
        return "WAR"


    # ------------------------------------------
    # FRIENDLY / CLAN-MATE BATTLES
    # ------------------------------------------

    if (
        game_mode == "friendly"
        and battle_type in [
            "friendly",
            "clanmate"
        ]
    ):
        return "FRIENDLY"


    # ------------------------------------------
    # CRAZY ARENA EVENT
    # ------------------------------------------

    if (
        battle_type == "trail"
        and game_mode == "crazy_arena"
        and deck_selection == "eventdeck"
    ):
        return "EVENT"


    # ------------------------------------------
    # UNKNOWN / UNCLASSIFIED MODE
    # ------------------------------------------

    return "OTHER"