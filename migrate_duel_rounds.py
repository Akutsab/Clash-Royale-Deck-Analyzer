import json

from database import (
    create_tables,
    get_connection
)

from collector import (
    store_duel_rounds
)


# --------------------------------------------------
# MIGRATE ALL EXISTING DUEL BATTLES
# --------------------------------------------------

def migrate_existing_duels():

    # Make sure all required database
    # tables exist before migration.
    create_tables()


    connection = get_connection()

    cursor = connection.cursor()


    try:

        # ------------------------------------------
        # FIND ALL STORED DUEL BATTLES
        # ------------------------------------------
        #
        # This detects Duel battles using:
        #
        # 1. Stored category:
        #       DUEL
        #
        # 2. Game mode:
        #       CW_Duel_1v1
        #
        # 3. Battle types:
        #       riverRaceDuel
        #       riverRaceDuelColosseum
        #
        # This also recovers older Duel battles
        # that may have been stored as OTHER.

        cursor.execute(
            """
            SELECT

                battle_id,

                battle_time,

                game_mode,

                battle_type,

                category,

                raw_battle

            FROM battles

            WHERE

                UPPER(
                    COALESCE(
                        category,
                        ''
                    )
                ) = 'DUEL'


                OR LOWER(
                    COALESCE(
                        game_mode,
                        ''
                    )
                ) = 'cw_duel_1v1'


                OR LOWER(
                    COALESCE(
                        battle_type,
                        ''
                    )
                ) IN (

                    'riverraceduel',

                    'riverraceduelcolosseum'
                )

            ORDER BY

                battle_time DESC
            """
        )


        duel_battles = (
            cursor.fetchall()
        )


        print(
            "Stored Duel battles found:",
            len(duel_battles)
        )


        total_rounds_stored = 0

        successfully_processed = 0

        skipped_battles = 0


        # ------------------------------------------
        # PROCESS EVERY STORED DUEL
        # ------------------------------------------

        for row in duel_battles:


            battle_id = row[
                "battle_id"
            ]


            raw_battle = row[
                "raw_battle"
            ]


            battle_type = (
                row["battle_type"]
                or
                "Unknown"
            )


            # --------------------------------------
            # SKIP EMPTY RAW JSON
            # --------------------------------------

            if not raw_battle:


                print(
                    f"{battle_id[:12]}... "
                    "skipped: raw battle is empty."
                )


                skipped_battles += 1

                continue


            # --------------------------------------
            # CONVERT RAW JSON TO DICTIONARY
            # --------------------------------------

            try:


                battle = json.loads(
                    raw_battle
                )


            except (
                json.JSONDecodeError,
                TypeError
            ):


                print(
                    f"{battle_id[:12]}... "
                    "skipped: invalid raw JSON."
                )


                skipped_battles += 1

                continue


            # --------------------------------------
            # GET TEAM AND OPPONENT
            # --------------------------------------

            team = battle.get(
                "team",
                []
            )


            opponents = battle.get(
                "opponent",
                []
            )


            # --------------------------------------
            # SKIP INCOMPLETE BATTLES
            # --------------------------------------

            if not team or not opponents:


                print(
                    f"{battle_id[:12]}... "
                    "skipped: team or opponent "
                    "data is missing."
                )


                skipped_battles += 1

                continue


            player = team[0]

            opponent = opponents[0]


            # --------------------------------------
            # STORE TEAM PLAYER'S ROUND DECKS
            # --------------------------------------

            team_rounds_stored = (
                store_duel_rounds(

                    cursor,

                    battle_id,

                    player,

                    opponent,

                    "TEAM"
                )
            )


            # --------------------------------------
            # STORE OPPONENT'S ROUND DECKS
            # --------------------------------------

            opponent_rounds_stored = (
                store_duel_rounds(

                    cursor,

                    battle_id,

                    opponent,

                    player,

                    "OPPONENT"
                )
            )


            # --------------------------------------
            # COUNT NEW ROUND-DECK RECORDS
            # --------------------------------------

            rounds_added = (

                team_rounds_stored

                +

                opponent_rounds_stored
            )


            total_rounds_stored += (
                rounds_added
            )


            successfully_processed += 1


            print(
                f"{battle_id[:12]}... "
                f"| {battle_type} "
                f"| {rounds_added} "
                "new Duel round deck(s)"
            )


        # ------------------------------------------
        # SAVE ALL CHANGES
        # ------------------------------------------

        connection.commit()


        print(
            "\nMigration completed."
        )


        print(
            "Duel battles processed:",
            successfully_processed
        )


        print(
            "Duel battles skipped:",
            skipped_battles
        )


        print(
            "New Duel round decks stored:",
            total_rounds_stored
        )


    # ----------------------------------------------
    # ROLLBACK IF AN ERROR OCCURS
    # ----------------------------------------------

    except Exception:


        connection.rollback()

        raise


    # ----------------------------------------------
    # ALWAYS CLOSE DATABASE CONNECTION
    # ----------------------------------------------

    finally:


        connection.close()


# --------------------------------------------------
# RUN THIS FILE DIRECTLY
# --------------------------------------------------

if __name__ == "__main__":

    migrate_existing_duels()