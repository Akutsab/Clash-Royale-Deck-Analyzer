import hashlib
import json

from api import (
    clean_player_tag,
    get_battle_log
)

from classifier import classify_battle

from database import (
    create_tables,
    get_connection
)


# --------------------------------------------------
# CREATE A UNIQUE ID FOR EVERY BATTLE
# --------------------------------------------------

def create_battle_id(
    battle
):

    battle_time = battle.get(
        "battleTime",
        ""
    )


    team = battle.get(
        "team",
        []
    )


    opponents = battle.get(
        "opponent",
        []
    )


    team_tag = (

        team[0].get(
            "tag",
            ""
        )

        if team

        else ""
    )


    opponent_tag = (

        opponents[0].get(
            "tag",
            ""
        )

        if opponents

        else ""
    )


    unique_string = (

        f"{battle_time}|"

        f"{team_tag}|"

        f"{opponent_tag}"
    )


    return hashlib.sha256(

        unique_string.encode(
            "utf-8"
        )

    ).hexdigest()


# --------------------------------------------------
# EXTRACT CARD INFORMATION
# --------------------------------------------------

def get_cards(
    cards
):

    return [

        {

            "id":
                card.get(
                    "id"
                ),

            "name":
                card.get(
                    "name",
                    "Unknown Card"
                ),

            "image_url":
                (
                    card.get(
                        "iconUrls",
                        {}
                    )
                    .get(
                        "medium"
                    )
                )
        }

        for card in cards

        if card.get(
            "id"
        ) is not None
    ]


# --------------------------------------------------
# EXTRACT A NORMAL PLAYER DECK
# --------------------------------------------------

def get_deck(
    player
):

    cards = player.get(
        "cards",
        []
    )


    return get_cards(
        cards
    )


# --------------------------------------------------
# DETERMINE WIN, LOSS, OR DRAW
# --------------------------------------------------

def get_result(

    player_crowns,

    opponent_crowns

):


    if (
        player_crowns
        >
        opponent_crowns
    ):

        return "WIN"


    if (
        player_crowns
        <
        opponent_crowns
    ):

        return "LOSS"


    return "DRAW"


# --------------------------------------------------
# CHECK WHETHER A BATTLE EXISTS
# --------------------------------------------------

def battle_exists(

    cursor,

    battle_id

):


    cursor.execute(
        """
        SELECT battle_id

        FROM battles

        WHERE battle_id = ?
        """,

        (
            battle_id,
        )
    )


    return (
        cursor.fetchone()
        is not None
    )


# --------------------------------------------------
# STORE GENERAL BATTLE INFORMATION
# --------------------------------------------------

def store_battle_information(

    cursor,

    battle,

    battle_id,

    category

):


    cursor.execute(
        """
        INSERT OR IGNORE INTO battles (

            battle_id,

            battle_time,

            game_mode,

            battle_type,

            deck_selection,

            category,

            arena_name,

            raw_battle

        )

        VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?
        )
        """,

        (

            battle_id,


            battle.get(
                "battleTime",
                ""
            ),


            battle.get(
                "gameMode",
                {}
            ).get(
                "name",
                ""
            ),


            battle.get(
                "type",
                ""
            ),


            battle.get(
                "deckSelection",
                ""
            ),


            category,


            battle.get(
                "arena",
                {}
            ).get(
                "name",
                ""
            ),


            json.dumps(
                battle
            )
        )
    )


# --------------------------------------------------
# STORE ONE NORMAL PLAYER DECK
# --------------------------------------------------

def store_normal_player(

    cursor,

    battle_id,

    player,

    opponent,

    side

):


    deck = get_deck(
        player
    )


    # Normal Clash Royale decks
    # must contain exactly 8 cards.

    if len(deck) != 8:

        return False


    player_crowns = player.get(
        "crowns",
        0
    )


    opponent_crowns = opponent.get(
        "crowns",
        0
    )


    result = get_result(

        player_crowns,

        opponent_crowns
    )


    cursor.execute(
        """
        INSERT OR IGNORE INTO
        battle_players (

            battle_id,

            player_tag,

            player_name,

            opponent_tag,

            opponent_name,

            deck,

            crowns,

            opponent_crowns,

            result,

            side

        )

        VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
        )
        """,

        (

            battle_id,


            player.get(
                "tag",
                ""
            ),


            player.get(
                "name",
                "Unknown Player"
            ),


            opponent.get(
                "tag",
                ""
            ),


            opponent.get(
                "name",
                "Unknown Player"
            ),


            json.dumps(
                deck
            ),


            player_crowns,


            opponent_crowns,


            result,


            side
        )
    )


    return (
        cursor.rowcount > 0
    )


# --------------------------------------------------
# STORE DUEL ROUND DECKS
# --------------------------------------------------

def store_duel_rounds(

    cursor,

    battle_id,

    player,

    opponent,

    side

):


    rounds = player.get(
        "rounds",
        []
    )


    opponent_rounds = opponent.get(
        "rounds",
        []
    )


    rounds_stored = 0


    for round_index, round_data in enumerate(

        rounds

    ):


        round_number = (
            round_index + 1
        )


        cards = round_data.get(
            "cards",
            []
        )


        deck = get_cards(
            cards
        )


        # Ignore incomplete Duel rounds.

        if len(deck) != 8:

            continue


        player_crowns = round_data.get(
            "crowns",
            0
        )


        if (
            round_index
            <
            len(
                opponent_rounds
            )
        ):

            opponent_crowns = (

                opponent_rounds[
                    round_index
                ].get(
                    "crowns",
                    0
                )
            )

        else:

            opponent_crowns = 0


        result = get_result(

            player_crowns,

            opponent_crowns
        )


        cursor.execute(
            """
            INSERT OR IGNORE INTO
            duel_round_decks (

                battle_id,

                player_tag,

                player_name,

                opponent_tag,

                opponent_name,

                round_number,

                deck,

                crowns,

                opponent_crowns,

                result,

                side

            )

            VALUES (
                ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?
            )
            """,

            (

                battle_id,


                player.get(
                    "tag",
                    ""
                ),


                player.get(
                    "name",
                    "Unknown Player"
                ),


                opponent.get(
                    "tag",
                    ""
                ),


                opponent.get(
                    "name",
                    "Unknown Player"
                ),


                round_number,


                json.dumps(
                    deck
                ),


                player_crowns,


                opponent_crowns,


                result,


                side
            )
        )


        if cursor.rowcount > 0:

            rounds_stored += 1


    return rounds_stored


# --------------------------------------------------
# SAVE ONE COMPLETE BATTLE
# --------------------------------------------------

def save_battle(

    connection,

    battle

):


    team = battle.get(
        "team",
        []
    )


    opponents = battle.get(
        "opponent",
        []
    )


    # Skip incomplete battles.

    if (
        not team
        or
        not opponents
    ):

        return {

            "new_battle":
                False,

            "duel_rounds_stored":
                0
        }


    player = team[0]

    opponent = opponents[0]


    battle_id = create_battle_id(
        battle
    )


    category = classify_battle(
        battle
    )


    cursor = connection.cursor()


    already_exists = battle_exists(

        cursor,

        battle_id
    )


    # Store parent battle if it
    # does not already exist.

    if not already_exists:

        store_battle_information(

            cursor,

            battle,

            battle_id,

            category
        )


    # ----------------------------------------------
    # DUEL BATTLE
    # ----------------------------------------------

    if category == "DUEL":


        team_rounds_stored = (

            store_duel_rounds(

                cursor,

                battle_id,

                player,

                opponent,

                "TEAM"
            )
        )


        opponent_rounds_stored = (

            store_duel_rounds(

                cursor,

                battle_id,

                opponent,

                player,

                "OPPONENT"
            )
        )


        return {

            "new_battle":

                not already_exists,

            "duel_rounds_stored":

                (
                    team_rounds_stored

                    +

                    opponent_rounds_stored
                )
        }


    # ----------------------------------------------
    # NORMAL BATTLE
    # ----------------------------------------------

    if not already_exists:


        store_normal_player(

            cursor,

            battle_id,

            player,

            opponent,

            "TEAM"
        )


        store_normal_player(

            cursor,

            battle_id,

            opponent,

            player,

            "OPPONENT"
        )


    return {

        "new_battle":

            not already_exists,

        "duel_rounds_stored":

            0
    }


# --------------------------------------------------
# FETCH AND STORE RECENT BATTLES
# --------------------------------------------------

def collect_player_battles(

    player_tag

):


    create_tables()


    player_tag = clean_player_tag(
        player_tag
    )


    print(
        "Collecting battles for:",
        player_tag
    )


    battles = get_battle_log(
        player_tag
    )


    connection = get_connection()


    new_battles = 0

    duplicate_battles = 0

    duel_rounds_stored = 0


    for battle in battles:


        result = save_battle(

            connection,

            battle
        )


        if result[
            "new_battle"
        ]:

            new_battles += 1


        else:

            duplicate_battles += 1


        duel_rounds_stored += (

            result[
                "duel_rounds_stored"
            ]
        )


    connection.commit()

    connection.close()


    print(
        "Battles received:",
        len(battles)
    )


    print(
        "New battles stored:",
        new_battles
    )


    print(
        "Duplicates skipped:",
        duplicate_battles
    )


    print(
        "New Duel round decks stored:",
        duel_rounds_stored
    )


    # Keep the existing keys because
    # app.py already uses them.

    return {

        "received":
            len(battles),

        "new":
            new_battles,

        "duplicates":
            duplicate_battles,

        "duel_rounds_stored":
            duel_rounds_stored
    }


# --------------------------------------------------
# RUN COLLECTOR DIRECTLY
# --------------------------------------------------

if __name__ == "__main__":


    PLAYER_TAG = "#R0LL28PVP"


    collect_player_battles(

        PLAYER_TAG
    )