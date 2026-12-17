from datetime import date, timedelta

from dashboard.demo.transport import make_demo_transport_rows, weekday_factor

LINES = [
    {"id": "metro-1", "mode": "metro", "code": "1"},
    {"id": "rer-a", "mode": "rer", "code": "A"},
]


def days(start: date, n: int) -> list[str]:
    return [(start + timedelta(days=i)).isoformat() for i in range(n)]


def test_weekday_factor():
    assert weekday_factor(date(2026, 12, 16)) == 1.0
    assert weekday_factor(date(2026, 12, 19)) == 0.7
    assert weekday_factor(date(2026, 12, 20)) == 0.5


def test_count_rows_and_nonneg_int():
    dates = days(date(2026, 11, 17), 30)
    rows = make_demo_transport_rows(LINES, dates)
    assert len(rows) == len(LINES) * len(dates)
    assert all(isinstance(r["disruptions"], int) and r["disruptions"] >= 0 for r in rows)


def test_deterministic():
    dates = days(date(2026, 11, 17), 10)
    assert make_demo_transport_rows(LINES, dates) == make_demo_transport_rows(LINES, dates)


def test_shifted_window_keeps_overlap():
    a = make_demo_transport_rows(LINES, days(date(2026, 11, 17), 28))
    b = make_demo_transport_rows(LINES, days(date(2026, 11, 18), 28))
    key = {(r["line_id"], r["date"]): r["disruptions"] for r in a}
    assert all(
        key[(r["line_id"], r["date"])] == r["disruptions"]
        for r in b
        if (r["line_id"], r["date"]) in key
    )


def test_weekday_mean_exceeds_weekend_mean():
    lines = [
        {"id": i, "mode": "metro", "code": i}
        for i in ["metro-1", "metro-4", "metro-6", "metro-9", "metro-13", "rer-a", "rer-b"]
    ]
    rows = make_demo_transport_rows(lines, days(date(2026, 11, 16), 28))
    wd = [r["disruptions"] for r in rows if date.fromisoformat(r["date"]).weekday() < 5]
    we = [r["disruptions"] for r in rows if date.fromisoformat(r["date"]).weekday() >= 5]
    assert sum(wd) / len(wd) > sum(we) / len(we)
