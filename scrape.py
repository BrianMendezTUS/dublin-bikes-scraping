"""Save one snapshot of every Dublin Bikes station to a daily CSV file."""
import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import requests

API_KEY = os.environ["JCDECAUX_API_KEY"]
URL = "https://api.jcdecaux.com/vls/v3/stations"

FIELDS = [
    "scraped_at", "number", "name", "lat", "lng", "status",
    "bike_stands", "available_bikes", "available_bike_stands", "last_update",
]


def main():
    params = {"contract": "dublin", "apiKey": API_KEY}
    response = requests.get(URL, params=params, timeout=30)
    if not response.ok:  # don't print the URL, it contains the key
        raise SystemExit(f"API request failed: HTTP {response.status_code}")
    stations = response.json()

    now = datetime.now(timezone.utc)
    path = Path("data") / f"{now:%Y-%m-%d}.csv"
    path.parent.mkdir(exist_ok=True)
    is_new = not path.exists()

    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()
        for station in stations:
            total = station["totalStands"]
            writer.writerow({
                "scraped_at": now.isoformat(timespec="seconds"),
                "number": station["number"],
                "name": station["name"],
                "lat": station["position"]["latitude"],
                "lng": station["position"]["longitude"],
                "status": station["status"],
                "bike_stands": total["capacity"],
                "available_bikes": total["availabilities"]["bikes"],
                "available_bike_stands": total["availabilities"]["stands"],
                "last_update": station["lastUpdate"],
            })

    print(f"Saved {len(stations)} stations to {path}")


if __name__ == "__main__":
    main()
