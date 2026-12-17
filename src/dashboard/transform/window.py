"""Date axis helpers."""

from datetime import date, timedelta


def window_dates(today: date, days: int) -> list[str]:
    """Return `days` ISO dates ascending, ending yesterday."""
    return [(today - timedelta(days=n)).isoformat() for n in range(days, 0, -1)]
