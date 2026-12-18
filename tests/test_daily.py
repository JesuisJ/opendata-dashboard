import json
from pathlib import Path

from dashboard.transform.daily import (
    air_daily_rows,
    group_by_date,
    merge_rows,
    weather_daily_rows,
)

FIX = Path(__file__).resolve().parent / "fixtures" / "open_meteo"


def load(name):
    return json.loads((FIX / f"{name}.json").read_text(encoding="utf-8"))


def hourly(day, pm, aqi):
    times = [f"{day}T{h:02d}:00" for h in range(24)]
    return {"time": times, "pm2_5": pm, "european_aqi": aqi}


def test_group_by_date_uses_local_date_prefix():
    g = group_by_date(["2026-12-01T23:00", "2026-12-02T00:00"], [1, 2])
    assert g == {"2026-12-01": [1], "2026-12-02": [2]}


def test_air_mean_and_max_skip_null():
    pm = [10.0] * 22 + [None, None]
    aqi = [30] * 21 + [80, None, None]
    rows = air_daily_rows({"hourly": hourly("2026-12-01", pm, aqi)})
    assert rows == [{"date": "2026-12-01", "pm25_mean": 10.0, "eaqi_max": 80}]


def test_air_too_few_valid_hours_gives_none():
    pm = [10.0] * 17 + [None] * 7
    rows = air_daily_rows({"hourly": hourly("2026-12-01", pm, [50] * 24)})
    assert rows[0]["pm25_mean"] is None and rows[0]["eaqi_max"] == 50


def test_air_fixture_has_32_days():
    rows = air_daily_rows(load("air_paris"))
    assert len(rows) == 32
    assert rows[0]["date"] == "2026-11-17" and rows[-1]["date"] == "2026-12-18"


def test_weather_rows_match_fixture():
    rows = weather_daily_rows(load("weather_seoul"))
    assert len(rows) == 32
    assert rows[0] == {
        "date": "2026-11-17",
        "temp_max_c": 12.4,
        "temp_min_c": 8.9,
        "precip_mm": 7.1,
    }


def test_merge_fills_missing_side_with_none():
    w = [{"date": "2026-12-01", "temp_max_c": 1, "temp_min_c": 0, "precip_mm": 0.0}]
    a = [{"date": "2026-12-02", "pm25_mean": 5.0, "eaqi_max": 20}]
    rows = merge_rows(w, a)
    assert [r["date"] for r in rows] == ["2026-12-01", "2026-12-02"]
    assert rows[0]["pm25_mean"] is None and rows[1]["temp_max_c"] is None
    assert rows[1]["eaqi_max"] == 20
