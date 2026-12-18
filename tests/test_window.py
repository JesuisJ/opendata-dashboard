from datetime import UTC, date, datetime, timedelta

import pytest

from dashboard.transform.window import keep_complete_days, local_today, window_dates


def test_window_dates_length_order_ends_yesterday():
    dates = window_dates(date(2026, 12, 17), 30)
    assert len(dates) == 30 and dates == sorted(dates)
    assert dates[-1] == "2026-12-16" and dates[0] == "2026-11-17"


def test_local_today_uses_city_timezone():
    now = datetime(2026, 12, 17, 20, 30, tzinfo=UTC)
    assert local_today("Europe/Paris", now) == date(2026, 12, 17)
    assert local_today("Asia/Seoul", now) == date(2026, 12, 18)


def test_local_today_rejects_naive_datetime():
    with pytest.raises(ValueError):
        local_today("Europe/Paris", datetime(2026, 12, 17, 5, 0))


def _rows(first: str, n: int):
    start = date.fromisoformat(first)
    return [{"date": (start + timedelta(days=i)).isoformat()} for i in range(n)]


def test_keep_complete_days_drops_today_and_old_days():
    rows = _rows("2026-11-17", 32)  # 11-17 .. 12-18
    kept = keep_complete_days(rows, date(2026, 12, 18), 30)
    assert len(kept) == 30
    assert kept[0]["date"] == "2026-11-18" and kept[-1]["date"] == "2026-12-17"


def test_keep_complete_days_with_gap_keeps_calendar_window():
    rows = [r for r in _rows("2026-12-10", 8) if r["date"] != "2026-12-13"]
    kept = keep_complete_days(rows, date(2026, 12, 17), 5)
    assert [r["date"] for r in kept] == ["2026-12-12", "2026-12-14", "2026-12-15", "2026-12-16"]
