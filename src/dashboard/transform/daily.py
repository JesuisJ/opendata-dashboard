"""Raw Open-Meteo payloads to per-date rows (dates are the city's local dates)."""

from dashboard.transform.summary import max_or_none, mean_or_none

WEATHER_KEYS = ("temp_max_c", "temp_min_c", "precip_mm")
AIR_KEYS = ("pm25_mean", "eaqi_max")
MIN_VALID_HOURS = 18  # fewer valid hours in a day -> that day's air values are None


def weather_daily_rows(payload: dict) -> list[dict]:
    d = payload["daily"]
    return [
        {"date": t, "temp_max_c": hi, "temp_min_c": lo, "precip_mm": p}
        for t, hi, lo, p in zip(
            d["time"],
            d["temperature_2m_max"],
            d["temperature_2m_min"],
            d["precipitation_sum"],
            strict=True,
        )
    ]


def group_by_date(times: list[str], values: list) -> dict[str, list]:
    """Group hourly values by local date (first 10 chars of the time string)."""
    groups: dict[str, list] = {}
    for t, v in zip(times, values, strict=True):
        groups.setdefault(t[:10], []).append(v)
    return groups


def _enough(values: list) -> bool:
    return sum(v is not None for v in values) >= MIN_VALID_HOURS


def air_daily_rows(payload: dict) -> list[dict]:
    h = payload["hourly"]
    pm = group_by_date(h["time"], h["pm2_5"])
    aqi = group_by_date(h["time"], h["european_aqi"])
    return [
        {
            "date": day,
            "pm25_mean": mean_or_none(pm[day]) if _enough(pm[day]) else None,
            "eaqi_max": max_or_none(aqi[day]) if _enough(aqi[day]) else None,
        }
        for day in sorted(pm)
    ]


def merge_rows(weather: list[dict], air: list[dict]) -> list[dict]:
    """Join by date; a date missing on one side gets None for that side's fields."""
    w = {r["date"]: r for r in weather}
    a = {r["date"]: r for r in air}
    rows = []
    for day in sorted(set(w) | set(a)):
        row = {"date": day, **dict.fromkeys(WEATHER_KEYS + AIR_KEYS)}
        row.update(w.get(day, {}))
        row.update(a.get(day, {}))
        rows.append(row)
    return rows
