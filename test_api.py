from api import get_player, get_battle_log


PLAYER_TAG = "#YUPPPVY8Y"


player = get_player(PLAYER_TAG)

print("Player:", player["name"])

print("Trophies:", player["trophies"])


battles = get_battle_log(PLAYER_TAG)

print("Battles received:", len(battles))


for battle in battles:

    print(
        battle["battleTime"],
        battle["gameMode"]["name"]
    )