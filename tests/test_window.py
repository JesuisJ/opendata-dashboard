from datetime import date

from dashboard.transform.window import window_dates


def test_window_dates_length_order_ends_yesterday():
    dates = window_dates(date(2026, 12, 17), 30)
    assert len(dates) == 30 and dates == sorted(dates)
    assert dates[-1] == "2026-12-16" and dates[0] == "2026-11-17"
