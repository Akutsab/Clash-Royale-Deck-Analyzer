import json

from api import get_battle_log


PLAYER_TAG = "#R0LL28PVP"


battles = get_battle_log(
    PLAYER_TAG
)


duel_count = 0


for battle in battles:

    battle_type = (
        battle.get(
            "type",
            ""
        )
        .lower()
    )


    game_mode = (
        battle.get(
            "gameMode",
            {}
        )
        .get(
            "name",
            ""
        )
        .lower()
    )


    if (
        battle_type == "riverraceduel"
        or game_mode == "cw_duel_1v1"
    ):

        duel_count += 1

        print(
            "\n"
            + "=" * 70
        )

        print(
            f"DUEL BATTLE #{duel_count}"
        )

        print(
            "=" * 70
        )


        print(
            json.dumps(
                battle,
                indent=4
            )
        )


if duel_count == 0:

    print(
        "No Duel battles found "
        "in the current API battle log."
    )