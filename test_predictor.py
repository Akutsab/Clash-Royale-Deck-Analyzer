from predictor import predict_top_decks


PLAYER_TAG = "#YUYR99U"

CATEGORY = "PATH_OF_LEGENDS"


result = predict_top_decks(
    PLAYER_TAG,
    CATEGORY
)


print(
    "Battles analyzed:",
    result["total_battles"]
)

print(
    "Decay rate:",
    result["decay_rate"]
)

print(
    "Confidence:",
    result["confidence"]
)

print(
    "Reason:",
    result["confidence_reason"]
)


print(
    "\nTOP 4 DECK PREDICTIONS"
)


for rank, prediction in enumerate(
    result["predictions"],
    start=1
):

    print(
        f"\n{rank}. Probability: "
        f"{prediction['probability']}%"
    )

    print(
        "Used:",
        prediction["usage_count"],
        "time(s)"
    )

    print(
        "Last used:",
        prediction["last_used"]
    )


    for card in prediction["deck"]:

        print(
            " -",
            card["name"]
        )


print(
    "\nTop 4 coverage:",
    result["top_four_coverage"],
    "%"
)

print(
    "Other decks:",
    result["other_probability"],
    "%"
)