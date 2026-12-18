"""Open-Meteo requests: build URLs and fetch weather and air quality for one city."""

from urllib.parse import urlencode

WEATHER_ENDPOINT = "https://api.open-meteo.com/v1/forecast"
AIR_ENDPOINT = "https://air-quality-api.open-meteo.com/v1/air-quality"
WEATHER_DAILY = ("temperature_2m_max", "temperature_2m_min", "precipitation_sum")
AIR_HOURLY = ("pm2_5", "european_aqi")


def _build_url(endpoint: str, city: dict, extra: dict, past_days: int) -> str:
    params = {
        "latitude": city["lat"],
        "longitude": city["lon"],
        **extra,
        "timezone": city["timezone"],
        "past_days": past_days,
        "forecast_days": 1,
    }
    return f"{endpoint}?{urlencode(params, safe=',/')}"


def build_weather_url(city: dict, past_days: int) -> str:
    return _build_url(WEATHER_ENDPOINT, city, {"daily": ",".join(WEATHER_DAILY)}, past_days)


def build_air_url(city: dict, past_days: int) -> str:
    return _build_url(AIR_ENDPOINT, city, {"hourly": ",".join(AIR_HOURLY)}, past_days)


def _check_shape(payload, block: str, names: tuple[str, ...], label: str) -> dict:
    """Raise ValueError naming the first missing key; return the payload."""
    if not isinstance(payload, dict) or not isinstance(payload.get(block), dict):
        raise ValueError(f"{label}: response has no '{block}' object")
    for key in ("time", *names):
        if key not in payload[block]:
            raise ValueError(f"{label}: '{block}' is missing '{key}'")
    return payload


def fetch_weather(city: dict, get_json, past_days: int) -> dict:
    payload = get_json(build_weather_url(city, past_days))
    return _check_shape(payload, "daily", WEATHER_DAILY, f"weather {city['id']}")


def fetch_air(city: dict, get_json, past_days: int) -> dict:
    payload = get_json(build_air_url(city, past_days))
    return _check_shape(payload, "hourly", AIR_HOURLY, f"air {city['id']}")


def fetch_city(city: dict, get_json, past_days: int) -> dict:
    """Two requests for one city. Returns {"weather": payload, "air": payload}."""
    return {
        "weather": fetch_weather(city, get_json, past_days),
        "air": fetch_air(city, get_json, past_days),
    }
