import json
from pathlib import Path

from dashboard.transform.bikes import summarize_snapshot, top_stations
from dashboard.transform.velib import STALE_SECONDS, _bike_counts, join_stations

FIX = Path(__file__).resolve().parent / "fixtures" / "velib"


def _load(name):
    return json.loads((FIX / f"{name}.json").read_text(encoding="utf-8"))


def _joined():
    return join_stations(_load("station_information"), _load("station_status"))


def test_exclusion_rules_keep_only_active_known_stations():
    rows, excluded = _joined()
    assert [r["id"] for r in rows] == ["101", "102", "103", "107"]
    assert excluded == 3  # not renting, stale, no station_information


def test_row_values_come_from_both_feeds():
    row = _joined()[0][0]
    assert row == {
        "id": "101",
        "name": "Rivoli - Louvre",
        "capacity": 20,
        "mechanical": 5,
        "ebike": 3,
        "docks": 12,
    }


def test_stale_boundary_is_inclusive():
    info, status = _load("station_information"), _load("station_status")
    as_of = status["lastUpdatedOther"]
    status["data"]["stations"][0]["last_reported"] = as_of - STALE_SECONDS
    status["data"]["stations"][1]["last_reported"] = as_of - STALE_SECONDS - 1
    ids = [r["id"] for r in join_stations(info, status)[0]]
    assert "101" in ids and "102" not in ids


def test_not_installed_and_bad_counts_are_excluded():
    info, status = _load("station_information"), _load("station_status")
    status["data"]["stations"][0]["is_installed"] = 0
    status["data"]["stations"][2]["num_bikes_available_types"] = None
    ids = [r["id"] for r in join_stations(info, status)[0]]
    assert "101" not in ids and "103" not in ids


def test_bike_counts_parsing():
    assert _bike_counts([{"mechanical": 2}, {"ebike": 1}]) == (2, 1)
    assert _bike_counts([{"mechanical": 2}]) is None
    assert _bike_counts([{"mechanical": -1}, {"ebike": 1}]) is None
    assert _bike_counts("x") is None


def test_summary_totals_and_shares():
    s = summarize_snapshot(_joined()[0])
    assert s == {
        "stations": 4,
        "bikes": 8 + 0 + 20 + 19,
        "mechanical": 5 + 0 + 10 + 15,
        "ebike": 3 + 0 + 10 + 4,
        "docks": 12 + 20 + 0 + 11,
        "empty_stations": 1,
        "full_stations": 1,
        "partial_stations": 2,
    }


def test_top_stations_sorted_with_stable_ties():
    top = top_stations(_joined()[0], 2)
    assert [t["id"] for t in top] == ["103", "107"]
    assert set(top[0]) == {"id", "name", "mechanical", "ebike", "docks", "capacity"}
