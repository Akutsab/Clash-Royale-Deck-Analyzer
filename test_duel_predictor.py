from duel_predictor import predict_duel_decks


PLAYER_TAG = "#R0LL28PVP"


result = predict_duel_decks(

    PLAYER_TAG

)


print(

    "Player:",

    result[
        "player_tag"
    ]
)


print(

    "Duel matches analyzed:",

    result[
        "total_duels"
    ]
)


print(

    "Round decks analyzed:",

    result[
        "total_round_decks"
    ]
)


print(

    "Deck families found:",

    result.get(
        "deck_family_count",
        0
    )
)


print(

    "Decay rate:",

    result[
        "decay_rate"
    ]
)


print(

    "Confidence:",

    result[
        "confidence"
    ]
)


print(

    "Reason:",

    result[
        "confidence_reason"
    ]
)


possible_sets = result.get(

    "possible_sets",

    []

)


if not possible_sets:


    print(

        "\nNo complete three-deck "
        "Duel set could be created."

    )


for duel_set in possible_sets:


    print(

        "\n"
        + "=" * 70

    )


    print(

        "POSSIBLE DUEL SET",

        duel_set[
            "set_number"
        ]

    )


    print(

        "Set probability:",

        f"{duel_set['probability']}%"

    )


    print(

        "Combined weighted score:",

        duel_set[
            "weighted_score"
        ]

    )


    for prediction in duel_set[

        "decks"

    ]:


        print(

            "\n"
            + "-" * 60

        )


        print(

            "Predicted Duel Deck",

            prediction[
                "position"
            ]

        )


        print(

            "Used:",

            prediction[
                "usage_count"
            ],

            "time(s)"

        )


        print(

            "Last used:",

            prediction[
                "last_used"
            ]

        )


        print(

            "Exact variants:",

            prediction[
                "variant_count"
            ]

        )


        print(

            "\nCards:"

        )


        for card in prediction[

            "deck"

        ]:


            print(

                " -",

                card[
                    "name"
                ]

            )