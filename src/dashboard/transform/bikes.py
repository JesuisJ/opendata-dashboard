"""Station rows to a snapshot summary (totals, empty/full counts, top stations)."""

TOP_COUNT = 10


def _bikes(station: dict) -> int:
    return station["mechanical"] + station["ebike"]


def summarize_snapshot(stations: list[dict]) -> dict:
    mechanical = sum(s["mechanical"] for s in stations)
    ebike = sum(s["ebike"] for s in stations)
    return {
        "stations": len(stations),
        "bikes": mechanical + ebike,
        "mechanical": mechanical,
        "ebike": ebike,
        "docks": sum(s["docks"] for s in stations),
        "empty_stations": sum(1 for s in stations if s["mechanical"] + s["ebike"] == 0),
        "full_stations": sum(1 for s in stations if s["docks"] == 0),
        "partial_stations": sum(1 for s in stations if _bikes(s) > 0 and s["docks"] > 0),
    }


def top_stations(stations: list[dict], count: int = TOP_COUNT) -> list[dict]:
    """Stations with the most bikes (ties broken by id so the output is stable)."""
    ranked = sorted(stations, key=lambda s: (-(s["mechanical"] + s["ebike"]), s["id"]))
    keys = ("id", "name", "mechanical", "ebike", "docks", "capacity")
    return [{k: s[k] for k in keys} for s in ranked[:count]]
