import requests
import time

BASE = "https://season.iglaots.net/"

pages = {
    "Strona glowna": BASE,
    "Power Gamers": BASE + "?view=powergamers",
    "Highscores": BASE + "?view=highscores&skill=level&vocation=-1&page=0"
}

print("=== IGLAOTS CONNECTION TEST ===")

for name, url in pages.items():
    try:
        response = requests.get(
            url,
            headers={
                "User-Agent": "IglaOTS-Stats/1.0"
            },
            timeout=30
        )

        print(f"{name}: HTTP {response.status_code}")

        if response.status_code == 200:
            print("Dostep OK")
        elif response.status_code == 403:
            print("Dostep zabroniony")
        elif response.status_code == 429:
            print("Limit zapytan - koniec testu")
            break

    except requests.RequestException as error:
        print(f"Blad: {error}")

    time.sleep(5)

print("=== KONIEC TESTU ===")
