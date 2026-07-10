import json

from database import get_connection


def test_duel_database():

    connection = get_connection()

    cursor = connection.cursor()


    # --------------------------------------------------
    # TOTAL DUEL ROUND RECORDS
    # --------------------------------------------------

    cursor.execute(
        """
        SELECT COUNT(*) AS total

        FROM duel_round_decks
        """
    )

    total_records = cursor.fetchone()["total"]


    print(
        "Total Duel round-deck records:",
        total_records
    )


    # --------------------------------------------------
    # DUEL RECORDS GROUPED BY PLAYER
    # --------------------------------------------------

    cursor.execute(
        """
        SELECT

            player_tag,

            player_name,

            COUNT(*) AS deck_count

        FROM duel_round_decks

        GROUP BY

            player_tag,

            player_name

        ORDER BY deck_count DESC
        """
    )

    players = cursor.fetchall()


    print(
        "\nDUEL DECKS BY PLAYER"
    )

    print(
        "-" * 60
    )


    for player in players:

        print(
            f"{player['player_name']} "
            f"({player['player_tag']}) "
            f"→ {player['deck_count']} deck(s)"
        )


    # --------------------------------------------------
    # DISPLAY EVERY STORED DUEL DECK
    # --------------------------------------------------

    cursor.execute(
        """
        SELECT

            d.battle_id,

            b.battle_time,

            d.player_tag,

            d.player_name,

            d.opponent_tag,

            d.opponent_name,

            d.round_number,

            d.deck,

            d.crowns,

            d.opponent_crowns,

            d.result,

            d.side

        FROM duel_round_decks AS d

        JOIN battles AS b

        ON d.battle_id = b.battle_id

        ORDER BY

            b.battle_time DESC,

            d.side DESC,

            d.round_number ASC
        """
    )


    records = cursor.fetchall()


    print(
        "\nSTORED DUEL ROUND DECKS"
    )

    print(
        "=" * 80
    )


    for record in records:

        deck = json.loads(
            record["deck"]
        )


        card_names = [

            card.get(
                "name",
                "Unknown Card"
            )

            for card in deck
        ]


        print(
            "\nBattle time:",
            record["battle_time"]
        )


        print(
            "Player:",
            record["player_name"],
            record["player_tag"]
        )


        print(
            "Opponent:",
            record["opponent_name"],
            record["opponent_tag"]
        )


        print(
            "Side:",
            record["side"]
        )


        print(
            "Round:",
            record["round_number"]
        )


        print(
            "Result:",
            record["result"]
        )


        print(
            "Crowns:",
            record["crowns"],
            "-",
            record["opponent_crowns"]
        )


        print(
            "Cards stored:",
            len(card_names)
        )


        print(
            "Deck:"
        )


        for card_name in card_names:

            print(
                " -",
                card_name
            )


        print(
            "-" * 80
        )


    # --------------------------------------------------
    # VALIDATION
    # --------------------------------------------------

    invalid_decks = []


    for record in records:

        deck = json.loads(
            record["deck"]
        )


        card_ids = [

            card.get(
                "id"
            )

            for card in deck
        ]


        # Every Duel deck should have
        # exactly 8 cards and 8 unique IDs.

        if (
            len(deck) != 8
            or
            len(set(card_ids)) != 8
        ):

            invalid_decks.append(
                {

                    "battle_id":
                        record["battle_id"],

                    "player_tag":
                        record["player_tag"],

                    "round_number":
                        record["round_number"],

                    "card_count":
                        len(deck),

                    "unique_card_count":
                        len(
                            set(card_ids)
                        )
                }
            )


    print(
        "\nVALIDATION RESULT"
    )

    print(
        "=" * 80
    )


    if not invalid_decks:

        print(
            "SUCCESS: Every stored Duel round "
            "contains exactly 8 unique cards."
        )


    else:

        print(
            "WARNING: Invalid Duel decks found:"
        )


        for invalid_deck in invalid_decks:

            print(
                invalid_deck
            )


    connection.close()


if __name__ == "__main__":

    test_duel_database()