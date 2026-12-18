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
        "id": station["id"],
        "name": f"Demo station {station['id'].split('-')[-1].upper()}",
        "capacity": station["capacity"],
        "mechanical": total - ebike,
        "ebike": ebike,
        "docks": station["capacity"] - total,
    }


def make_demo_station_rows(stations: list[dict], day: str) -> list[dict]:
    """One snapshot row per DEMO station for a single day."""
    return [make_station_snapshot(s, day) for s in stations]
