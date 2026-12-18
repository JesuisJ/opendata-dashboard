"""Date axis helpers: local today, complete-day window, date list."""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo


def window_dates(today: date, days: int) -> list[str]:
    """Return `days` ISO dates ascending, ending yesterday."""
    return [(today - timedelta(days=n)).isoformat() for n in range(days, 0, -1)]


def local_today(timezone: str, now_utc: datetime) -> date:
    """Calendar date in the city's timezone. `now_utc` must be timezone-aware."""
    if now_utc.tzinfo is None:
        raise ValueError("now_utc must be timezone-aware")
    return now_utc.astimezone(ZoneInfo(timezone)).date()


def keep_complete_days(rows: list[dict], today: date, days: int) -> list[dict]:
    """Keep rows of the last `days` complete days (today excluded), sorted by date."""
    allowed = set(window_dates(today, days))
    return sorted((r for r in rows if r["date"] in allowed), key=lambda r: r["date"])
