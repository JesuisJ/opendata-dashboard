from dashboard.transform.bikes import fill_rate, latest_snapshot, pivot_by_station, summarize_bikes

DATES = ["2026-12-15", "2026-12-16"]
ROWS = [
    {"station_id": "a", "date": "2026-12-15", "mechanical": 5, "ebike": 5},
    {"station_id": "a", "date": "2026-12-16", "mechanical": 8, "ebike": 2},
]


def test_fill_rate_bounds():
    assert fill_rate(0, 20) == 0
    assert fill_rate(20, 20) == 1
    assert fill_rate(None, 20) is None


def test_pivot_and_latest_is_last_date():
    s = pivot_by_station(ROWS + [], ["a", "b"], DATES)
    assert s["b"] == {"mechanical": [None, None], "ebike": [None, None]}
    assert latest_snapshot(s, DATES)["a"] == {"mechanical": 8, "ebike": 2}


def test_summarize():
    s = pivot_by_station(ROWS, ["a", "b"], DATES)
    out = summarize_bikes(s, [{"id": "a", "capacity": 20}, {"id": "b", "capacity": 20}], DATES)
    assert out["fill_rate_mean"]["a"] == 0.5
    assert out["fill_rate_mean"]["b"] is None


def test_fill_rate_daily_values_and_none():
    from dashboard.transform.bikes import fill_rate_daily

    entry = {"mechanical": [5, None, 0], "ebike": [5, 3, 0]}
    assert fill_rate_daily(entry, 20) == [0.5, None, 0.0]
