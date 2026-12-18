from dashboard.demo.bikes import make_demo_station_rows
from dashboard.transform.mobility_rows import validate_station_rows

STATIONS = [{"id": "demo-a", "capacity": 35}, {"id": "demo-b", "capacity": 24}]


def test_within_capacity_and_contract():
    rows = make_demo_station_rows(STATIONS, "2026-12-17")
    assert len(rows) == 2
    validate_station_rows(rows)
    for r in rows:
        assert r["mechanical"] + r["ebike"] + r["docks"] == r["capacity"]


def test_deterministic():
    a = make_demo_station_rows(STATIONS, "2026-12-17")
    assert a == make_demo_station_rows(STATIONS, "2026-12-17")


def test_demo_names_say_demo():
    assert make_demo_station_rows(STATIONS, "2026-12-17")[0]["name"] == "Demo station A"
