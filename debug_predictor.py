import predictor

print("Predictor loaded from:")
print(predictor.__file__)

result = predictor.predict_top_decks(
    "#YUYR99U",
    "PATH_OF_LEGENDS"
)

print("\nFirst prediction keys:")

if result["predictions"]:
    print(
        result["predictions"][0].keys()
    )
else:
    print("No predictions found")