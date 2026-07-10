import json
import math
from collections import defaultdict

from database import get_connection
from api import clean_player_tag


# Different game modes use different recency weights
DECAY_RATES = {
    "LADDER": 0.25,
    "PATH_OF_LEGENDS": 0.22,
    "FRIENDLY": 0.08,
    "WAR": 0.05,
    "DUEL": 0.05,
    "EVENT": 0.10
}


# --------------------------------------------------
# CREATE A UNIQUE IDENTITY FOR AN EXACT DECK
# --------------------------------------------------

def normalize_deck(deck):

    card_ids = sorted(

        card["id"]

        for card in deck

        if card.get("id") is not None
    )

    return tuple(card_ids)


# --------------------------------------------------
# COUNT COMMON CARDS BETWEEN TWO DECKS
# --------------------------------------------------

def get_common_card_count(
    first_deck,
    second_deck
):

    first_cards = set(
        first_deck
    )

    second_cards = set(
        second_deck
    )

    common_cards = (

        first_cards.intersection(
            second_cards
        )
    )

    return len(
        common_cards
    )


# --------------------------------------------------
# CONVERT BATTLE POSITION INTO READABLE TEXT
# --------------------------------------------------

def get_last_used_text(
    position
):

    if position == 0:

        return "Latest battle"


    if position == 1:

        return "1 battle ago"


    return (
        f"{position} battles ago"
    )


# --------------------------------------------------
# GROUP 7/8-CARD DECK VARIANTS
# --------------------------------------------------

def create_deck_families(
    exact_decks
):

    families = []


    # Decks are already sorted
    # from highest weighted score
    # to lowest weighted score

    for deck_data in exact_decks:

        added_to_family = False


        for family in families:

            representative_key = (

                family[
                    "representative_key"
                ]
            )


            common_card_count = (

                get_common_card_count(

                    deck_data[
                        "deck_key"
                    ],

                    representative_key
                )
            )


            # Group decks if they have
            # at least 7 common cards

            if common_card_count >= 7:


                family[
                    "variants"
                ].append(
                    deck_data
                )


                family[
                    "score"
                ] += deck_data[
                    "score"
                ]


                family[
                    "usage_count"
                ] += deck_data[
                    "usage_count"
                ]


                family[
                    "last_used_position"
                ] = min(

                    family[
                        "last_used_position"
                    ],

                    deck_data[
                        "last_used_position"
                    ]
                )


                added_to_family = True

                break


        # Create a new family
        if not added_to_family:


            families.append(
                {

                    "representative_key":

                        deck_data[
                            "deck_key"
                        ],


                    "representative_deck":

                        deck_data[
                            "deck"
                        ],


                    "score":

                        deck_data[
                            "score"
                        ],


                    "usage_count":

                        deck_data[
                            "usage_count"
                        ],


                    "last_used_position":

                        deck_data[
                            "last_used_position"
                        ],


                    "variants": [

                        deck_data
                    ]
                }
            )


    # Sort deck families
    # by weighted probability

    families.sort(

        key=lambda family:

            family[
                "score"
            ],

        reverse=True
    )


    return families


# --------------------------------------------------
# CALCULATE PREDICTION CONFIDENCE
# --------------------------------------------------

def calculate_confidence(

    total_battles,

    top_four_coverage,

    top_family_probability
):


    if total_battles < 5:


        return (

            "VERY LOW",

            "Very few relevant battles "
            "are available."
        )


    if (

        total_battles >= 20

        and

        top_four_coverage >= 75

        and

        top_family_probability >= 35

    ):


        return (

            "HIGH",

            "The player repeatedly uses "
            "a small group of deck families."
        )


    if (

        total_battles >= 10

        and

        top_four_coverage >= 60

        and

        top_family_probability >= 20

    ):


        return (

            "MEDIUM",

            "The player shows consistent "
            "deck-family preferences."
        )


    return (

        "LOW",

        "The player frequently changes "
        "deck families, so the prediction "
        "is less certain."
    )


# --------------------------------------------------
# MAIN PREDICTION FUNCTION
# --------------------------------------------------

def predict_top_decks(

    player_tag,

    category,

    top_n=4
):


    # Clean player tag

    player_tag = clean_player_tag(

        player_tag
    )


    # Match database category format

    category = category.upper()


    # Select recency weighting

    decay_rate = DECAY_RATES.get(

        category,

        0.10
    )


    # --------------------------------------------------
    # GET PLAYER BATTLES FROM DATABASE
    # --------------------------------------------------

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute(
        """
        SELECT

            bp.deck,

            b.battle_time

        FROM battle_players AS bp


        JOIN battles AS b

        ON bp.battle_id = b.battle_id


        WHERE bp.player_tag = ?

        AND b.category = ?


        ORDER BY b.battle_time DESC
        """,

        (

            player_tag,

            category
        )
    )


    battles = cursor.fetchall()


    connection.close()


    # --------------------------------------------------
    # NO BATTLES FOUND
    # --------------------------------------------------

    if not battles:


        return {

            "total_battles": 0,


            "decay_rate":

                decay_rate,


            "predictions": [],


            "top_four_coverage": 0,


            "other_probability": 0,


            "confidence":

                "INSUFFICIENT DATA",


            "confidence_reason":

                "No battles were found "
                "for this category."
        }


    # --------------------------------------------------
    # EXACT DECK INFORMATION
    # --------------------------------------------------

    deck_scores = defaultdict(
        float
    )


    deck_usage_counts = defaultdict(
        int
    )


    deck_information = {}


    last_used_positions = {}


    # --------------------------------------------------
    # CALCULATE EXACT-DECK SCORES
    # --------------------------------------------------

    for battle_index, battle in enumerate(

        battles
    ):


        deck = json.loads(

            battle[
                "deck"
            ]
        )


        deck_key = normalize_deck(

            deck
        )


        # Latest battle:
        #
        # e^0 = weight of 1
        #
        # Older battles receive
        # gradually lower weights

        weight = math.exp(

            -decay_rate

            * battle_index
        )


        # Add weighted score

        deck_scores[

            deck_key

        ] += weight


        # Add usage count

        deck_usage_counts[

            deck_key

        ] += 1


        # Save card information

        if deck_key not in (

            deck_information

        ):


            deck_information[

                deck_key

            ] = deck


        # First appearance is
        # the latest appearance

        if deck_key not in (

            last_used_positions

        ):


            last_used_positions[

                deck_key

            ] = battle_index


    # --------------------------------------------------
    # TOTAL WEIGHTED SCORE
    # --------------------------------------------------

    total_score = sum(

        deck_scores.values()
    )


    # --------------------------------------------------
    # CREATE EXACT-DECK OBJECTS
    # --------------------------------------------------

    exact_decks = []


    for deck_key, score in (

        deck_scores.items()

    ):


        exact_decks.append(
            {

                "deck_key":

                    deck_key,


                "deck":

                    deck_information[

                        deck_key

                    ],


                "score":

                    score,


                "usage_count":

                    deck_usage_counts[

                        deck_key

                    ],


                "last_used_position":

                    last_used_positions[

                        deck_key

                    ]
            }
        )


    # Highest weighted exact
    # decks come first

    exact_decks.sort(

        key=lambda deck:

            deck[
                "score"
            ],

        reverse=True
    )


    # --------------------------------------------------
    # GROUP EXACT DECKS INTO FAMILIES
    # --------------------------------------------------

    deck_families = (

        create_deck_families(

            exact_decks
        )
    )


    # --------------------------------------------------
    # CREATE TOP FAMILY PREDICTIONS
    # --------------------------------------------------

    predictions = []


    for family in (

        deck_families[
            :top_n
        ]

    ):


        family_probability = (

            family[
                "score"
            ]

            /

            total_score

        ) * 100


        # ----------------------------------------------
        # CREATE EXACT VARIANT INFORMATION
        # ----------------------------------------------

        variants = []


        family_score = (

            family[
                "score"
            ]
        )


        sorted_variants = sorted(

            family[
                "variants"
            ],

            key=lambda variant:

                variant[
                    "score"
                ],

            reverse=True
        )


        for variant in (

            sorted_variants

        ):


            # Probability only
            # inside this family

            probability_inside_family = (

                variant[
                    "score"
                ]

                /

                family_score

            ) * 100


            # Probability among
            # every stored deck

            overall_probability = (

                variant[
                    "score"
                ]

                /

                total_score

            ) * 100


            variants.append(
                {

                    "deck":

                        variant[
                            "deck"
                        ],


                    "probability":

                        round(

                            probability_inside_family,

                            2
                        ),


                    "overall_probability":

                        round(

                            overall_probability,

                            2
                        ),


                    "usage_count":

                        variant[
                            "usage_count"
                        ],


                    "last_used":

                        get_last_used_text(

                            variant[
                                "last_used_position"
                            ]
                        )
                }
            )


        # ----------------------------------------------
        # ADD FAMILY PREDICTION
        # ----------------------------------------------

        predictions.append(
            {

                # Highest weighted exact
                # deck represents family

                "deck":

                    family[
                        "representative_deck"
                    ],


                "probability":

                    round(

                        family_probability,

                        2
                    ),


                "usage_count":

                    family[
                        "usage_count"
                    ],


                "last_used":

                    get_last_used_text(

                        family[
                            "last_used_position"
                        ]
                    ),


                # Required by app.py

                "variant_count":

                    len(
                        variants
                    ),


                # Required by app.py

                "variants":

                    variants
            }
        )


    # --------------------------------------------------
    # TOP-FOUR COVERAGE
    # --------------------------------------------------

    top_four_coverage = round(

        sum(

            prediction[

                "probability"

            ]

            for prediction

            in predictions
        ),

        2
    )


    # --------------------------------------------------
    # OTHER DECK-FAMILY PROBABILITY
    # --------------------------------------------------

    other_probability = round(

        max(

            0,

            100

            - top_four_coverage
        ),

        2
    )


    # --------------------------------------------------
    # CONFIDENCE
    # --------------------------------------------------

    top_family_probability = (

        predictions[0][

            "probability"

        ]

        if predictions

        else 0
    )


    confidence, confidence_reason = (

        calculate_confidence(

            len(
                battles
            ),

            top_four_coverage,

            top_family_probability
        )
    )


    # --------------------------------------------------
    # FINAL RESULT
    # --------------------------------------------------

    return {

        "total_battles":

            len(
                battles
            ),


        "decay_rate":

            decay_rate,


        "predictions":

            predictions,


        "top_four_coverage":

            top_four_coverage,


        "other_probability":

            other_probability,


        "confidence":

            confidence,


        "confidence_reason":

            confidence_reason
    }