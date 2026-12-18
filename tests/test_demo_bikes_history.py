from datetime import date

from dashboard.demo.bikes_history import make_demo_history
from dashboard.transform.history import validate_history

STATIONS = [{"id": "demo-a", "capacity": 35}, {"id": "demo-b", "capacity": 24}]
TODAY = date(2026, 12, 17)
FIELDS = {
    "date", "as_of", "stations", "bikes", "mechanical", "ebike", "docks",
    "empty_stations", "full_stations", "partial_stations", "excluded_stations",
}  # fmt: skip


def test_thirty_days_oldest_first_ending_today():
    records = make_demo_history(STATIONS, TODAY)
    dates = [r["date"] for r in records]
    assert len(records) == 30 and dates == sorted(dates)
    assert dates[0] == "2026-11-18" and dates[-1] == "2026-12-17"


def test_fields_and_contract():
    records = make_demo_history(STATIONS, TODAY)
    validate_history(records)
    for r in records:
        assert set(r) == FIELDS
        assert r["mechanical"] + r["ebike"] == r["bikes"]
        assert r["as_of"].startswith(r["date"])


def test_deterministic():
    assert make_demo_history(STATIONS, TODAY) == make_demo_history(STATIONS, TODAY)
