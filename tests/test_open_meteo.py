import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

from dashboard.config import load_cities
from dashboard.fetch import open_meteo as om

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "open_meteo"
CITIES = {c["id"]: c for c in load_cities(ROOT / "config" / "cities.json")}


def fake_get_json(calls):
    def get(url):
        calls.append(url)
        kind = "air" if "air-quality" in url else "weather"
        city = "seoul" if "Asia" in url else "paris"
        return json.loads((FIX / f"{kind}_{city}.json").read_text(encoding="utf-8"))

    return get


def query(url):
    return {k: v[0] for k, v in parse_qs(urlparse(url).query).items()}


def test_weather_url_params():
    q = query(om.build_weather_url(CITIES["paris"], 31))
    assert q["daily"] == "temperature_2m_max,temperature_2m_min,precipitation_sum"
    assert (q["past_days"], q["forecast_days"], q["timezone"]) == ("31", "1", "Europe/Paris")
    assert "hourly" not in q


def test_air_url_params_and_host():
    url = om.build_air_url(CITIES["seoul"], 31)
    assert urlparse(url).netloc == "air-quality-api.open-meteo.com"
    q = query(url)
    assert q["hourly"] == "pm2_5,european_aqi"
    assert q["timezone"] == "Asia/Seoul"
    assert "daily" not in q


@pytest.mark.parametrize("builder", [om.build_weather_url, om.build_air_url])
def test_no_key_in_url(builder):
    q = query(builder(CITIES["paris"], 31))
    assert not [k for k in q if "key" in k.lower() or "token" in k.lower()]


def test_fetch_city_makes_two_calls_with_expected_shape():
    calls = []
    result = om.fetch_city(CITIES["paris"], fake_get_json(calls), 31)
    assert len(calls) == 2
    assert len(result["weather"]["daily"]["time"]) == 32
    assert len(result["air"]["hourly"]["time"]) == 768


def test_five_cities_make_ten_calls():
    calls = []
    for city in CITIES.values():
        om.fetch_city(city, lambda url: (calls.append(url), _empty_ok(url))[1], 31)
    assert len(calls) == 10


def _empty_ok(url):
    if "air-quality" in url:
        return {"hourly": {"time": [], "pm2_5": [], "european_aqi": []}}
    return {
        "daily": {
            "time": [],
            "temperature_2m_max": [],
            "temperature_2m_min": [],
            "precipitation_sum": [],
        }
    }


def test_missing_variable_raises_clear_error():
    bad = json.loads((FIX / "weather_paris.json").read_text(encoding="utf-8"))
    del bad["daily"]["precipitation_sum"]
    with pytest.raises(ValueError, match="precipitation_sum"):
        om.fetch_weather(CITIES["paris"], lambda url: bad, 31)


def test_missing_block_raises_clear_error():
    with pytest.raises(ValueError, match="hourly"):
        om.fetch_air(CITIES["paris"], lambda url: {"error": True}, 31)
