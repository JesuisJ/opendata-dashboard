"""DEMO daily mode counts in the same row format as the real aggregate (fixed seed)."""

from datetime import date

from dashboard.demo.seed import rng_for
from dashboard.transform.mobility_counts import MODE_IDS
from dashboard.transform.window import window_dates

BASE = {
    "bikes": 230000,
    "scooters": 20000,
    "motorbikes": 60000,
    "cars": 470000,
    "vans": 30000,
    "heavy": 9000,
    "buses": 14000,
}
WEEKEND_FACTOR = {"bikes": 0.75, "scooters": 1.1, "motorbikes": 0.7, "cars": 0.85}
INCOMPLETE_OFFSET = 18  # this many days before today the DEMO feed is cut short


def _day_total(mode: str, day: str, weekend: bool) -> int:
    rng = rng_for("mobility", mode, day)
    factor = WEEKEND_FACTOR.get(mode, 0.8) if weekend else 1.0
    return int(BASE[mode] * factor * rng.uniform(0.9, 1.1))


def make_demo_mobility_rows(today, window: int, lead: int) -> list[dict]:
    """Rows for `window + lead` complete days, one of them cut short to show the flag."""
    dates = window_dates(today, window + lead)
    short = dates[-INCOMPLETE_OFFSET]
    names = {v: k for k, v in MODE_IDS.items()}
    rows = []
    for day in dates:
        weekend = date.fromisoformat(day).weekday() >= 5
        for mode in BASE:
            total = _day_total(mode, day, weekend)
            total = total // 30 if day == short else total
            rows.append({"day": day, "mode": names[mode], "total": total})
    return rows
