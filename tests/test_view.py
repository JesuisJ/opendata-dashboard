from dashboard.pipeline import build_bikes, build_demo_weather, build_transport
from dashboard.render.view import build_dashboard

DATES = ["2026-12-14", "2026-12-15", "2026-12-16"]
CITIES = [{"id": "paris", "lat": 48.8, "lon": 2.3, "timezone": "Europe/Paris"}]
LINES = [{"id": "metro-1", "mode": "metro", "code": "1"}]
STATIONS = [{"id": "demo-a", "capacity": 35}]


def _sections():
    return {
        "weather": build_demo_weather(CITIES, DATES),
        "transport": build_transport("demo", LINES, DATES),
        "bikes": build_bikes("demo", STATIONS, DATES),
    }


def test_required_keys_per_section():
    s = _sections()
    assert {"demo", "sources", "cities"} <= set(s["weather"])
    need = {"demo", "source", "scope", "dates", "lines", "series", "summary"}
    assert need <= set(s["transport"])
    assert {"demo", "source", "scope", "snapshot", "dates", "stations"} <= set(s["bikes"])
    assert s["bikes"]["snapshot"] == "daily"


def test_array_lengths_match_dates():
    s = _sections()
    n = len(DATES)
    for values in s["weather"]["cities"][0]["series"].values():
        assert len(values) == n
    assert all(len(v) == n for v in s["transport"]["series"].values())
    assert len(s["transport"]["summary"]["daily_total"]) == n
    assert len(s["transport"]["summary"]["weekday_mean"]) == 7
    for entry in s["bikes"]["series"].values():
        assert len(entry["mechanical"]) == n and len(entry["ebike"]) == n
    daily = s["bikes"]["summary"]["fill_rate_daily"]
    assert len(daily) == len(s["bikes"]["stations"])
    assert all(len(v) == n for v in daily.values())


def test_demo_is_boolean_and_demo_source_implies_true():
    s = _sections()
    assert all(isinstance(sec["demo"], bool) for sec in s.values())
    assert s["transport"]["source"].startswith("demo-") and s["transport"]["demo"] is True
    assert s["bikes"]["source"].startswith("demo-") and s["bikes"]["demo"] is True
    assert s["weather"]["demo"] is True


def test_top_level_structure():
    data = build_dashboard(_sections(), "2026-12-17T00:00:00Z", 30)
    assert data["schema_version"] == 2
    assert data["window_days"] == 30 and set(data["sections"]) == {"weather", "transport", "bikes"}
