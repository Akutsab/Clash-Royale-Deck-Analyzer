import os
import requests
from dotenv import load_dotenv
from urllib.parse import quote

load_dotenv()

API_KEY = os.getenv("CLASH_API_KEY")

BASE_URL = "https://api.clashroyale.com/v1"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}"
}


def clean_player_tag(player_tag):

    player_tag = player_tag.strip().upper()

    if not player_tag.startswith("#"):
        player_tag = "#" + player_tag

    return player_tag


def get_player(player_tag):

    player_tag = clean_player_tag(player_tag)

    encoded_tag = quote(player_tag)

    url = f"{BASE_URL}/players/{encoded_tag}"

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=15
    )

    response.raise_for_status()

    return response.json()


def get_battle_log(player_tag):

    player_tag = clean_player_tag(player_tag)

    encoded_tag = quote(player_tag)

    url = f"{BASE_URL}/players/{encoded_tag}/battlelog"

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=15
    )

    response.raise_for_status()

    return response.json()