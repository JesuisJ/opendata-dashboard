import copy
import json
from pathlib import Path

import pytest

from dashboard.transform.validate import validate_air, validate_weather

FIX = Path(__file__).resolve().parent / "fixtures" / "open_meteo"


def load(name):
    return json.loads((FIX / f"{name}.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("city", ["paris", "seoul"])
def test_recorded_fixtures_pass(city):
    validate_weather(load(f"weather_{city}"))
    validate_air(load(f"air_{city}"))


def test_weather_length_mismatch():
    p = load("weather_paris")
    p["daily"]["precipitation_sum"].pop()
    with pytest.raises(ValueError, match="length"):
        validate_weather(p)


def test_air_length_mismatch():
    p = load("air_paris")
    p["hourly"]["pm2_5"].append(1.0)
    with pytest.raises(ValueError, match="length"):
        validate_air(p)


def test_null_time_rejected():
    p = load("weather_paris")
    p["daily"]["time"][3] = None
    with pytest.raises(ValueError, match="time"):
        validate_weather(p)


def test_null_values_allowed_but_text_rejected():
    p = load("air_paris")
    p["hourly"]["pm2_5"][0] = None
    validate_air(p)
    bad = copy.deepcopy(p)
    bad["hourly"]["pm2_5"][1] = "7.1"
    with pytest.raises(ValueError, match="non-numeric"):
        validate_air(bad)


def test_unit_change_rejected():
    p = load("weather_paris")
    p["daily_units"]["temperature_2m_max"] = "°F"
    with pytest.raises(ValueError, match="unit"):
        validate_weather(p)
    q = load("air_paris")
    q["hourly_units"]["european_aqi"] = "US_AQI"
    with pytest.raises(ValueError, match="unit"):
        validate_air(q)


def test_missing_block_or_variable():
    with pytest.raises(ValueError, match="missing"):
        validate_weather({})
    p = load("weather_paris")
    del p["daily"]["temperature_2m_min"]
    with pytest.raises(ValueError, match="length"):
        validate_weather(p)
