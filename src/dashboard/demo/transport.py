"""DEMO transport disruption rows (fixed seed, no network)."""

from datetime import date

from dashboard.demo.seed import rng_for

BASE_BY_LINE = {
    "metro-1": 2,
    "metro-4": 3,
    "metro-6": 2,
    "metro-9": 3,
    "metro-13": 4,
    "rer-a": 3,
    "rer-b": 4,
}
DEFAULT_BASE = 2


def weekday_factor(day: date) -> float:
    return {5: 0.7, 6: 0.5}.get(day.weekday(), 1.0)


def make_line_count(line_id: str, day: str) -> int:
    rng = rng_for("transport", line_id, day)
    base = BASE_BY_LINE.get(line_id, DEFAULT_BASE)
    factor = weekday_factor(date.fromisoformat(day))
    return max(0, round(base * factor * rng.uniform(0.3, 1.7)))


def make_demo_transport_rows(lines: list[dict], dates: list[str]) -> list[dict]:
    return [
        {"line_id": line["id"], "date": day, "disruptions": make_line_count(line["id"], day)}
        for line in lines
        for day in dates
    ]
