"""Anomaly checks for the Vélib' snapshot and the day-to-day change. No I/O.

All limits are estimated from only 3 observations (stations 1392 + excluded 133 = 1525,
excluded share 8.7%, bikes 16,292 / 16,948, e-bike share ~35%). They are wide on purpose.
Limits are read from the module globals at call time, so tests can monkeypatch them.
"""

from datetime import date, timedelta

SNAPSHOT_LIMITS = {
    "feed_size": (1000, 2000),
    "excluded_share": (0.0, 0.30),
    "bikes": (5000, 30000),
    "ebike_share": (0.10, 0.70),
}
CHANGE_LIMITS = {
    "stations_ratio": 0.20,
    "excluded_count": 150,
    "bikes_ratio": 0.40,
}


def _check_range(label: str, value: float, low: float, high: float) -> None:
    if value < low or value > high:
        raise ValueError(f"velib: {label} {value} outside {low}..{high}")


def _share(part: int, whole: int) -> float | None:
    return part / whole if whole else None


def check_snapshot(summary: dict, excluded: int) -> None:
    size = summary["stations"] + excluded
    _check_range("feed_size", size, *SNAPSHOT_LIMITS["feed_size"])
    _check_range("excluded_share", excluded / size, *SNAPSHOT_LIMITS["excluded_share"])
    _check_range("bikes", summary["bikes"], *SNAPSHOT_LIMITS["bikes"])
    ebike = _share(summary["ebike"], summary["bikes"])
    if ebike is not None:
        _check_range("ebike_share", ebike, *SNAPSHOT_LIMITS["ebike_share"])


def previous_day_record(records: list[dict], local_date: str) -> dict | None:
    """The record of exactly the day before `local_date`, or None."""
    wanted = (date.fromisoformat(local_date) - timedelta(days=1)).isoformat()
    return next((r for r in records if r["date"] == wanted), None)


def _check_ratio(label: str, now: int, before: int, limit: float) -> None:
    ratio = _share(abs(now - before), before)
    if ratio is not None and ratio > limit:
        raise ValueError(f"velib: {label} change {ratio:.2f} outside 0..{limit}")


def check_against_previous(record: dict, previous: dict | None) -> None:
    if previous is None:
        return
    _check_ratio(
        "stations", record["stations"], previous["stations"], CHANGE_LIMITS["stations_ratio"]
    )
    _check_ratio("bikes", record["bikes"], previous["bikes"], CHANGE_LIMITS["bikes_ratio"])
    delta = abs(record["excluded_stations"] - previous["excluded_stations"])
    _check_range("excluded_change", delta, 0, CHANGE_LIMITS["excluded_count"])
