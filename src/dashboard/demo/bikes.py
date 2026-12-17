"""DEMO shared-bike snapshot rows (fixed seed, no network)."""

import math
from datetime import date

from dashboard.demo.seed import rng_for


def make_station_snapshot(station: dict, day: str) -> dict:
    rng = rng_for("bikes", station["id"], day)
    rate = rng.uniform(0.1, 0.9)
    if date.fromisoformat(day).weekday() >= 5:
        rate = min(1.0, rate + 0.1)
    total = math.floor(station["capacity"] * rate)
    ebike = math.floor(total * rng.uniform(0.2, 0.4))
    return {
        "station_id": station["id"],
        "date": day,
        "mechanical": total - ebike,
        "ebike": ebike,
    }


def make_demo_bike_rows(stations: list[dict], dates: list[str]) -> list[dict]:
    return [make_station_snapshot(s, day) for s in stations for day in dates]
