from datetime import date, timedelta

from dashboard.demo.bikes import make_demo_bike_rows

STATIONS = [{"id": "demo-a", "capacity": 35}, {"id": "demo-b", "capacity": 24}]


def days(start: date, n: int) -> list[str]:
    return [(start + timedelta(days=i)).isoformat() for i in range(n)]


def test_within_capacity():
    caps = {s["id"]: s["capacity"] for s in STATIONS}
    rows = make_demo_bike_rows(STATIONS, days(date(2026, 11, 17), 30))
    assert len(rows) == 60
    for r in rows:
        assert r["mechanical"] >= 0 and r["ebike"] >= 0
        assert r["mechanical"] + r["ebike"] <= caps[r["station_id"]]


def test_deterministic():
    d = days(date(2026, 11, 17), 10)
    assert make_demo_bike_rows(STATIONS, d) == make_demo_bike_rows(STATIONS, d)


def test_shifted_window_keeps_overlap():
    a = {
        (r["station_id"], r["date"]): r
        for r in make_demo_bike_rows(STATIONS, days(date(2026, 11, 17), 20))
    }
    for r in make_demo_bike_rows(STATIONS, days(date(2026, 11, 18), 20)):
        k = (r["station_id"], r["date"])
        if k in a:
            assert a[k] == r
