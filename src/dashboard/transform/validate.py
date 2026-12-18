"""Structure checks for raw Open-Meteo responses. Raise ValueError on any problem."""

WEATHER_UNITS = {"temperature_2m_max": "°C", "temperature_2m_min": "°C", "precipitation_sum": "mm"}
# Open-Meteo writes the micro sign as U+03BC (seen in recordings); accept U+00B5 too.
AIR_UNITS = {"pm2_5": ("μg/m³", "µg/m³"), "european_aqi": ("EAQI",)}


def _check_block(payload: dict, block: str, units: dict, label: str) -> None:
    data = payload.get(block)
    unit_map = payload.get(f"{block}_units")
    if not isinstance(data, dict) or not isinstance(unit_map, dict):
        raise ValueError(f"{label}: missing '{block}' or '{block}_units'")
    times = data.get("time")
    if not isinstance(times, list) or any(not isinstance(t, str) for t in times):
        raise ValueError(f"{label}: 'time' must be a list of strings (no null)")
    for name, allowed in units.items():
        _check_variable(data.get(name), unit_map.get(name), allowed, len(times), f"{label}.{name}")


def _check_variable(values, unit, allowed, length: int, label: str) -> None:
    if not isinstance(values, list) or len(values) != length:
        raise ValueError(f"{label}: length must equal time length {length}")
    if unit not in (allowed if isinstance(allowed, tuple) else (allowed,)):
        raise ValueError(f"{label}: unexpected unit {unit!r}")
    for v in values:
        if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float))):
            raise ValueError(f"{label}: non-numeric value {v!r}")


def validate_weather(payload: dict) -> None:
    _check_block(payload, "daily", WEATHER_UNITS, "weather")


def validate_air(payload: dict) -> None:
    _check_block(payload, "hourly", AIR_UNITS, "air")
