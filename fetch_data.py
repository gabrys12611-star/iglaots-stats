
import requests
import json
import re
from bs4 import BeautifulSoup
from datetime import datetime, timezone

URL = "https://season.iglaots.net/?view=powergamers"

response = requests.get(
    URL,
    headers={"User-Agent": "IglaOTS-Stats/1.0"},
    timeout=30
)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

data = {
    "updated": datetime.now(timezone.utc).isoformat(),
    "source": URL,
    "online": None,
    "powergamers": []
}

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

    if "character" not in headers:
        continue

    if "net exp" not in headers:
        continue

    players = []

    for row in table.find_all("tr"):
        cells = row.find_all("td")

        if len(cells) < 3:
            continue

        rank = cells[0].get_text(strip=True)
        name = cells[1].get_text(" ", strip=True)
        raw_exp = cells[2].get_text(strip=True)

        exp = re.sub(r"[,\s.+]", "", raw_exp)

        if not rank.isdigit():
            continue

        if not re.fullmatch(r"-?\d+", exp):
            continue

        players.append({
            "rank": int(rank),
            "name": name,
            "exp": int(exp)
        })

    if players:
        data["powergamers"] = players
        break

if not data["powergamers"]:
    raise RuntimeError(
        "Nie znaleziono rankingu Power Gamers"
    )

with open("data.json", "w", encoding="utf-8") as file:
    json.dump(
        data,
        file,
        ensure_ascii=False,
        indent=2
    )

print("Dane zapisane pomyslnie!")
print("Online:", data["online"])
print("Postacie:", len(data["powergamers"]))
