"""Paris multimodal counts: raw grouped rows -> per-day mode totals -> 30-day series."""

from datetime import date, timedelta
from statistics import median

from dashboard.transform.window import window_dates

MODE_IDS = {
    "Vélos": "bikes",
    "Trottinettes": "scooters",
    "2 roues motorisées": "motorbikes",
    "Véhicules légers < 3,5t": "cars",
    "van": "vans",
    "Véhicules lourds > 3,5t": "heavy",
    "Autobus et autocars": "buses",
}
MODES = tuple(MODE_IDS.values())
LEAD_DAYS = 7  # complete days before the window used as the anomaly baseline
MIN_BASELINE_DAYS = 3
INCOMPLETE_RATIO = 0.5


def _parse_day(text) -> date | None:
    """ISO date within a sane range, else None (the dataset has rows like 0001-01-02)."""
    try:
        day = date.fromisoformat(text)
    except (TypeError, ValueError):
        return None
    return day if day.year >= 2000 else None


def _check_row(row) -> None:
    if not isinstance(row, dict) or not {"day", "mode", "total"} <= set(row):
        raise ValueError(f"mobility row has unknown shape: {row!r}")
    total = row["total"]
    if isinstance(total, bool) or not isinstance(total, (int, float)) or total < 0:
        raise ValueError(f"mobility total must be a number >= 0: {row!r}")
    if row["mode"] not in MODE_IDS:
        raise ValueError(f"mobility: unknown mode {row['mode']!r}")


def parse_rows(rows: list) -> dict[str, dict[str, int]]:
    """{iso_date: {mode_id: total}}. Rows with malformed dates are dropped."""
    if not isinstance(rows, list) or not rows:
        raise ValueError("mobility: no rows")
    days: dict[str, dict[str, int]] = {}
    for row in rows:
        _check_row(row)
        day = _parse_day(row["day"])
        if day is not None:
            mode = MODE_IDS[row["mode"]]
            by_mode = days.setdefault(day.isoformat(), {})
            by_mode[mode] = by_mode.get(mode, 0) + int(row["total"])
    return days


def cut_to_window(days: dict, today: date, lead: int, window: int) -> dict:
    """Keep dates from today-(window+lead) to yesterday. Today is partial, so it is dropped."""
    first = today - timedelta(days=window + lead)
    return {d: v for d, v in days.items() if first <= date.fromisoformat(d) < today}


def flag_incomplete(days: dict, dates: list[str]) -> tuple[dict, list[dict]]:
    """Walk `dates` in order. A day under 50% of the median of the previous 7 valid days
    is dropped and listed. Returns (valid_days, flagged)."""
    valid: dict[str, dict] = {}
    flagged: list[dict] = []
    for d in dates:
        if d not in days:
            continue
        total = sum(days[d].values())
        recent = [sum(valid[v].values()) for v in list(valid)[-LEAD_DAYS:]]
        ref = median(recent) if len(recent) >= MIN_BASELINE_DAYS else None
        if ref is not None and total < INCOMPLETE_RATIO * ref:
            flagged.append({"date": d, "total": total, "reference": int(ref)})
        else:
            valid[d] = days[d]
    return valid, flagged


def build_series(valid: dict, dates: list[str]) -> dict[str, list]:
    """One list per mode over `dates`; days without valid data are None."""
    return {m: [valid[d].get(m) if d in valid else None for d in dates] for m in MODES}


def summarize_mobility(rows: list, today: date, window: int = 30) -> dict:
    """Raw rows -> {"dates", "series", "flagged"} for the last `window` complete days."""
    days = cut_to_window(parse_rows(rows), today, LEAD_DAYS, window)
    all_dates = window_dates(today, window + LEAD_DAYS)
    valid, flagged = flag_incomplete(days, all_dates)
    dates = window_dates(today, window)
    if not any(d in valid for d in dates):
        raise ValueError("mobility: no usable day in the window")
    return {
        "dates": dates,
        "series": build_series(valid, dates),
        "flagged": [f for f in flagged if f["date"] in dates],
    }
