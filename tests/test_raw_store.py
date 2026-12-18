import json

from dashboard.fetch.raw_store import load_raw, save_raw, wrap_raw


def test_round_trip_creates_parent_dirs(tmp_path):
    payload = {"daily": {"time": ["2026-12-01"], "temperature_2m_max": [1.5]}, "note": "é한"}
    record = wrap_raw(
        "open-meteo-weather", "paris", "https://x/y?z=1", payload, "2026-12-18T05:17:00Z"
    )
    path = tmp_path / "raw" / "open-meteo-weather" / "paris.json"
    save_raw(path, record)
    assert load_raw(path) == record
    assert json.loads(path.read_text(encoding="utf-8"))["payload"] == payload


def test_wrap_raw_fields():
    record = wrap_raw("s", "c", "u", {"a": 1}, "t")
    assert record == {
        "source": "s",
        "city_id": "c",
        "url": "u",
        "fetched_at": "t",
        "payload": {"a": 1},
    }
