import requests
import json
import re
import os

from decimal import Decimal
from bs4 import BeautifulSoup
from datetime import datetime, timezone

URL = "https://season.iglaots.net/?view=powergamers"
FILE = "data.json"

print("=== IGLAOTS DATA ENGINE 6.0 ===")

def parse_exp(value):
    value = value.strip().upper()
    value = value.replace(",", "")
    value = value.replace(" ", "")
    value = value.replace("+", "")

    match = re.fullmatch(
        r"(-?\d+(?:\.\d+)?)([KMBT]?)",
        value
    )

    if not match:
        return None

    number = Decimal(match.group(1))
    unit = match.group(2)

    multiplier = {
        "": 1,
        "K": 1000,
        "M": 1000000,
        "B": 1000000000,
        "T": 1000000000000
    }

    return int(number * multiplier[unit])


response = requests.get(
    URL,
    headers={
        "User-Agent": "IglaOTS-Stats/6.0",
        "Accept": "text/html"
    },
    timeout=30
)

print("HTTP:", response.status_code)

if response.status_code == 403:
    raise RuntimeError(
        "HTTP 403 - administracja musi "
        "umozliwic dostep skryptowi."
    )

response.raise_for_status()

soup = BeautifulSoup(
    response.text,
    "html.parser"
)

now = datetime.now(timezone.utc)

data = {
    "updated": now.isoformat(),
    "source": URL,
    "online": None,
    "powergamers": [],
    "history": {}
}

if os.path.exists(FILE):
    with open(FILE, encoding="utf-8") as file:
        old = json.load(file)

    if not re.search(
        r"test|demo",
        old.get("source", ""),
        re.IGNORECASE
    ):
        data["history"] = old.get("history", {})

text = soup.get_text(" ", strip=True)

online = re.search(
    r"PLAYERS:\s*([\d,]+)",
    text,
    re.IGNORECASE
)

if online:
    data["online"] = int(
        online.group(1).replace(",", "")
    )

for table in soup.find_all("table"):

    headers = [
        th.get_text(" ", strip=True).lower()
        for th in table.find_all("th")
    ]

    print("Kolumny:", headers)

    name_index = next(
        (
            i for i, h in enumerate(headers)
            if h in [
                "character",
                "name",
                "player",
                "character name"
            ]
        ),
        None
    )

    exp_index = next(
        (
            i for i, h in enumerate(headers)
            if h in [
                "net exp",
                "net experience",
                "exp gain",
                "experience gain"
            ]
        ),
        None
    )

    if name_index is None or exp_index is None:
        continue

    players = []

    for row in table.find_all("tr"):
        cells = row.find_all("td")

        if len(cells) <= max(name_index, exp_index):
            continue

        name = cells[name_index].get_text(
            " ", strip=True
        )

        raw_exp = cells[exp_index].get_text(
            " ", strip=True
        )

        exp = parse_exp(raw_exp)

        if not name or exp is None:
            continue

        players.append({
            "rank": len(players) + 1,
            "name": name,
            "exp": exp
        })

    if players:
        data["powergamers"] = players
        break

if not data["powergamers"]:
    raise RuntimeError(
        "Nie znaleziono rankingu. "
        "Sprawdz kolumny w logach."
    )

data["powergamers"].sort(
    key=lambda p: p["exp"],
    reverse=True
)

for rank, player in enumerate(
    data["powergamers"], 1
):
    player["rank"] = rank

    name = player["name"]

    history = data["history"].setdefault(
        name, []
    )

    history.append({
        "date": now.isoformat(),
        "exp": player["exp"]
    })

    data["history"][name] = history[-1440:]

with open(
    "data.tmp",
    "w",
    encoding="utf-8"
) as file:
    json.dump(
        data,
        file,
        ensure_ascii=False,
        indent=2
    )

os.replace("data.tmp", FILE)

print("=== SUKCES ===")
print("Online:", data["online"])
print("Postacie:", len(data["powergamers"]))
print("Historia zapisana")
