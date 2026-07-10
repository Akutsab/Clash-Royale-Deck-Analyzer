import json
import math

from collections import defaultdict
from itertools import combinations

from api import clean_player_tag
from database import get_connection


# ==================================================
# SETTINGS
# ==================================================

# Duel battles are less frequent, so older Duel
# history loses importance more slowly.
DUEL_DECAY_RATE = 0.08


# Decks with at least 7 common cards are treated
# as variants belonging to the same deck family.
MINIMUM_COMMON_CARDS = 7


# A full Duel loadout contains 3 decks.
MAX_DECKS_PER_SET = 3


# A Duel ending 2-0 reveals only 2 decks because
# the third round is never played.
MINIMUM_REVEALED_DECKS = 2


# Return at most 2 possible Duel sets.
MAX_PREDICTED_SETS = 2


# ==================================================
# NORMALIZE A DECK
# ==================================================

def normalize_deck(deck):

    card_ids = [

        card.get("id")

        for card in deck

        if card.get("id") is not None
    ]


    return tuple(
        sorted(card_ids)
    )


# ==================================================
# COUNT COMMON CARDS
# ==================================================

def count_common_cards(
    first_deck_key,
    second_deck_key
):

    first_cards = set(
        first_deck_key
    )


    second_cards = set(
        second_deck_key
    )


    return len(
        first_cards.intersection(
            second_cards
        )
    )


# ==================================================
# CHECK WHETHER TWO DECKS OVERLAP
# ==================================================

def decks_overlap(
    first_deck,
    second_deck
):

    first_card_ids = {

        card.get("id")

        for card in first_deck

        if card.get("id") is not None
    }


    second_card_ids = {

        card.get("id")

        for card in second_deck

        if card.get("id") is not None
    }


    return bool(
        first_card_ids.intersection(
            second_card_ids
        )
    )


# ==================================================
# CHECK WHETHER ALL DECKS IN A SET ARE COMPATIBLE
# ==================================================

def is_valid_duel_set(
    families
):

    for first_family, second_family in combinations(

        families,
        2

    ):


        first_deck = first_family[
            "representative_deck"
        ]


        second_deck = second_family[
            "representative_deck"
        ]


        if decks_overlap(

            first_deck,
            second_deck

        ):

            return False


    return True


# ==================================================
# FORMAT LAST-USED TEXT
# ==================================================

def get_last_used_text(
    duel_position
):

    if duel_position == 0:

        return "Latest Duel"


    if duel_position == 1:

        return "1 Duel ago"


    return (
        f"{duel_position} Duels ago"
    )


# ==================================================
# CREATE DECK FAMILIES
# ==================================================

def create_deck_families(
    exact_decks
):

    families = []


    for exact_deck in exact_decks:


        added_to_family = False


        for family in families:


            common_cards = count_common_cards(

                exact_deck[
                    "deck_key"
                ],

                family[
                    "representative_key"
                ]
            )


            # 7/8 or 8/8 common cards:
            # same Duel deck family.
            if (

                common_cards
                >=
                MINIMUM_COMMON_CARDS

            ):


                family[
                    "variants"
                ].append(
                    exact_deck
                )


                family[
                    "score"
                ] += exact_deck[
                    "score"
                ]


                family[
                    "usage_count"
                ] += exact_deck[
                    "usage_count"
                ]


                family[
                    "last_used_position"
                ] = min(

                    family[
                        "last_used_position"
                    ],

                    exact_deck[
                        "last_used_position"
                    ]
                )


                added_to_family = True

                break


        if not added_to_family:


            families.append(
                {

                    "representative_key":

                        exact_deck[
                            "deck_key"
                        ],


                    "representative_deck":

                        exact_deck[
                            "deck"
                        ],


                    "score":

                        exact_deck[
                            "score"
                        ],


                    "usage_count":

                        exact_deck[
                            "usage_count"
                        ],


                    "last_used_position":

                        exact_deck[
                            "last_used_position"
                        ],


                    "variants": [

                        exact_deck
                    ]
                }
            )


    families.sort(

        key=lambda family:

            family[
                "score"
            ],

        reverse=True
    )


    return families


# ==================================================
# CALCULATE CONFIDENCE
# ==================================================

def calculate_duel_confidence(

    duel_count,

    predicted_set_count,

    revealed_deck_count

):


    if duel_count == 0:


        return (

            "INSUFFICIENT DATA",

            "No stored Duel matches were found "
            "for this player."
        )


    # A stored Duel should reveal at least
    # two valid decks.
    if revealed_deck_count < 2:


        return (

            "INSUFFICIENT DATA",

            "Duel history was found, but fewer "
            "than two valid Duel decks could "
            "be extracted."
        )


    if predicted_set_count == 0:


        return (

            "INSUFFICIENT DATA",

            "Duel history exists, but no compatible "
            "Duel deck combination could be created."
        )


    if duel_count == 1:


        return (

            "VERY LOW",

            "Only one Duel match is available. "
            "The prediction mainly reflects the "
            "player's latest observed Duel decks."
        )


    if duel_count < 4:


        return (

            "LOW",

            "Only a small number of Duel matches "
            "are available. More Duel history is "
            "needed for a reliable prediction."
        )


    if duel_count < 8:


        return (

            "MEDIUM",

            "The player has some Duel history, "
            "but more matches would improve the "
            "reliability of the predicted sets."
        )


    return (

        "HIGH",

        "The player has enough Duel history "
        "to show repeated Duel deck-set patterns."
    )


# ==================================================
# FORMAT ONE DECK FAMILY
# ==================================================

def format_family(
    family
):

    variants = []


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


    for variant in sorted_variants:


        probability_inside_family = (

            variant[
                "score"
            ]

            /

            family[
                "score"
            ]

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


    return {

        "deck":

            family[
                "representative_deck"
            ],


        "weighted_score":

            round(

                family[
                    "score"
                ],

                4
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


        "variant_count":

            len(
                variants
            ),


        "variants":

            variants
    }


# ==================================================
# BUILD SETS OF A SPECIFIC SIZE
# ==================================================

def build_valid_sets(

    families,

    deck_count

):


    valid_sets = []


    for family_combination in combinations(

        families,

        deck_count

    ):


        # Duel decks cannot contain repeated cards.
        if not is_valid_duel_set(

            family_combination

        ):

            continue


        set_score = sum(

            family[
                "score"
            ]

            for family
            in family_combination
        )


        valid_sets.append(
            {

                "families":

                    family_combination,


                "score":

                    set_score
            }
        )


    return valid_sets


# ==================================================
# GENERATE VALID DUEL SETS
# ==================================================

def generate_duel_sets(

    families,

    max_sets=MAX_PREDICTED_SETS

):


    # Fewer than two deck families cannot form
    # a useful observed Duel prediction.
    if (

        len(families)

        <

        MINIMUM_REVEALED_DECKS

    ):

        return []


    # --------------------------------------------------
    # FIRST TRY COMPLETE THREE-DECK SETS
    # --------------------------------------------------

    valid_sets = []


    if (

        len(families)

        >=

        MAX_DECKS_PER_SET

    ):


        valid_sets = build_valid_sets(

            families,

            MAX_DECKS_PER_SET

        )


    # --------------------------------------------------
    # FALL BACK TO TWO REVEALED DECKS
    # --------------------------------------------------
    #
    # A Duel ending 2-0 contains only two played
    # rounds. Therefore, two compatible observed
    # decks are still a valid prediction.
    #
    # We use this fallback when:
    #
    # 1. Only two deck families are available.
    #
    # 2. Three or more families exist, but no
    #    compatible three-deck set can be formed.

    if not valid_sets:


        valid_sets = build_valid_sets(

            families,

            MINIMUM_REVEALED_DECKS

        )


    # Most historically likely sets first.
    valid_sets.sort(

        key=lambda duel_set:

            duel_set[
                "score"
            ],

        reverse=True
    )


    # Keep only the requested number of sets.
    selected_sets = (

        valid_sets[
            :max_sets
        ]
    )


    if not selected_sets:

        return []


    total_selected_score = sum(

        duel_set[
            "score"
        ]

        for duel_set
        in selected_sets
    )


    final_sets = []


    for set_number, duel_set in enumerate(

        selected_sets,

        start=1

    ):


        if total_selected_score > 0:


            set_probability = (

                duel_set[
                    "score"
                ]

                /

                total_selected_score

            ) * 100


        else:


            set_probability = 0


        decks = []


        for deck_position, family in enumerate(

            duel_set[
                "families"
            ],

            start=1

        ):


            formatted_family = format_family(

                family

            )


            formatted_family[
                "position"
            ] = deck_position


            decks.append(

                formatted_family

            )


        deck_count = len(

            decks

        )


        final_sets.append(
            {

                "set_number":

                    set_number,


                "probability":

                    round(

                        set_probability,

                        2
                    ),


                "weighted_score":

                    round(

                        duel_set[
                            "score"
                        ],

                        4
                    ),


                "deck_count":

                    deck_count,


                # True when all three decks
                # are represented.
                "is_complete":

                    (
                        deck_count
                        ==
                        MAX_DECKS_PER_SET
                    ),


                # A 2-0 Duel does not reveal
                # the unused third deck.
                "unrevealed_deck_count":

                    max(

                        0,

                        MAX_DECKS_PER_SET
                        -
                        deck_count
                    ),


                "decks":

                    decks
            }
        )


    return final_sets


# ==================================================
# MAIN DUEL PREDICTION FUNCTION
# ==================================================

def predict_duel_decks(

    player_tag,

    max_sets=MAX_PREDICTED_SETS

):


    player_tag = clean_player_tag(

        player_tag

    )


    connection = get_connection()

    cursor = connection.cursor()


    # --------------------------------------------------
    # GET THIS PLAYER'S DUEL ROUND DECKS
    # --------------------------------------------------

    cursor.execute(
        """
        SELECT

            d.battle_id,

            d.round_number,

            d.deck,

            d.result,

            b.battle_time

        FROM duel_round_decks AS d


        JOIN battles AS b

        ON d.battle_id = b.battle_id


        WHERE d.player_tag = ?


        ORDER BY

            b.battle_time DESC,

            d.round_number ASC
        """,

        (
            player_tag,
        )
    )


    records = cursor.fetchall()


    connection.close()


    # --------------------------------------------------
    # NO DUEL HISTORY
    # --------------------------------------------------

    if not records:


        return {

            "player_tag":

                player_tag,


            "total_duels":

                0,


            "total_round_decks":

                0,


            "deck_family_count":

                0,


            "possible_sets":

                [],


            "predictions":

                [],


            "confidence":

                "INSUFFICIENT DATA",


            "confidence_reason":

                "No stored Duel matches were "
                "found for this player.",


            "decay_rate":

                DUEL_DECAY_RATE
        }


    # --------------------------------------------------
    # FIND UNIQUE DUEL MATCHES
    # --------------------------------------------------

    duel_ids = []


    for record in records:


        battle_id = record[
            "battle_id"
        ]


        if battle_id not in duel_ids:


            duel_ids.append(

                battle_id

            )


    duel_positions = {

        battle_id:
            position

        for position, battle_id
        in enumerate(
            duel_ids
        )
    }


    total_duels = len(

        duel_ids

    )


    # --------------------------------------------------
    # CALCULATE EXACT-DECK SCORES
    # --------------------------------------------------

    exact_scores = defaultdict(

        float

    )


    exact_usage_counts = defaultdict(

        int

    )


    exact_deck_information = {}


    exact_last_used_positions = {}


    valid_round_deck_count = 0


    for record in records:


        try:


            deck = json.loads(

                record[
                    "deck"
                ]
            )


        except (
            json.JSONDecodeError,
            TypeError
        ):


            continue


        deck_key = normalize_deck(

            deck

        )


        # Ignore incomplete or invalid decks.
        if (

            len(
                deck_key
            )

            != 8

        ):

            continue


        valid_round_deck_count += 1


        duel_position = (

            duel_positions[

                record[
                    "battle_id"
                ]
            ]
        )


        # Every deck from the same Duel receives
        # the same recency weight.
        weight = math.exp(

            -DUEL_DECAY_RATE

            * duel_position
        )


        exact_scores[

            deck_key

        ] += weight


        exact_usage_counts[

            deck_key

        ] += 1


        if (

            deck_key

            not in

            exact_deck_information

        ):


            exact_deck_information[

                deck_key

            ] = deck


        if (

            deck_key

            not in

            exact_last_used_positions

        ):


            exact_last_used_positions[

                deck_key

            ] = duel_position


    # --------------------------------------------------
    # BUILD EXACT-DECK OBJECTS
    # --------------------------------------------------

    exact_decks = []


    for deck_key, score in (

        exact_scores.items()

    ):


        exact_decks.append(
            {

                "deck_key":

                    deck_key,


                "deck":

                    exact_deck_information[
                        deck_key
                    ],


                "score":

                    score,


                "usage_count":

                    exact_usage_counts[
                        deck_key
                    ],


                "last_used_position":

                    exact_last_used_positions[
                        deck_key
                    ]
            }
        )


    exact_decks.sort(

        key=lambda deck:

            deck[
                "score"
            ],

        reverse=True
    )


    # --------------------------------------------------
    # GROUP 7/8-CARD VARIANTS
    # --------------------------------------------------

    families = create_deck_families(

        exact_decks

    )


    # --------------------------------------------------
    # CREATE UP TO TWO POSSIBLE DUEL SETS
    # --------------------------------------------------

    possible_sets = generate_duel_sets(

        families,

        max_sets=max_sets

    )


    confidence, confidence_reason = (

        calculate_duel_confidence(

            total_duels,

            len(
                possible_sets
            ),

            valid_round_deck_count
        )
    )


    # --------------------------------------------------
    # FINAL RESULT
    # --------------------------------------------------

    return {

        "player_tag":

            player_tag,


        "total_duels":

            total_duels,


        "total_round_decks":

            valid_round_deck_count,


        "deck_family_count":

            len(
                families
            ),


        "possible_sets":

            possible_sets,


        # Kept for compatibility.
        "predictions":

            [],


        "confidence":

            confidence,


        "confidence_reason":

            confidence_reason,


        "decay_rate":

            DUEL_DECAY_RATE
    }