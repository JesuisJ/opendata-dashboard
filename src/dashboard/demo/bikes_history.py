"""DEMO 30-day bikes history (fixed seed, no network). Never stored anywhere."""

from datetime import date, timedelta

from dashboard.demo.bikes import make_demo_station_rows
from dashboard.demo.seed import rng_for
from dashboard.transform.bikes import summarize_snapshot
from dashboard.transform.history import make_daily_record

DEMO_HISTORY_DAYS = 30


def make_demo_history_record(stations: list[dict], day: str) -> dict:
    """One DEMO daily summary, built from the same DEMO stations as the snapshot."""
    summary = summarize_snapshot(make_demo_station_rows(stations, day))
    rng = rng_for("bikes-history", day)
    as_of = f"{day}T{rng.randint(4, 6):02d}:{rng.randint(0, 59):02d}:00Z"
    return make_daily_record({"as_of": as_of, "summary": summary, "excluded_stations": 0}, day)


def make_demo_history(stations: list[dict], today: date) -> list[dict]:
    """30 daily records ending at `today`, oldest first."""
    days = [today - timedelta(days=n) for n in range(DEMO_HISTORY_DAYS - 1, -1, -1)]
    return [make_demo_history_record(stations, d.isoformat()) for d in days]
