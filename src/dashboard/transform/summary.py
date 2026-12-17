"""Weather city summary (minimal; EAQI bands come with the transform task)."""


def mean_or_none(values: list) -> float | None:
    valid = [v for v in values if v is not None]
    return round(sum(valid) / len(valid), 1) if valid else None


def max_or_none(values: list):
    valid = [v for v in values if v is not None]
    return max(valid) if valid else None


def summarize_city(series: dict[str, list]) -> dict:
    precip = [v for v in series["precip_mm"] if v is not None]
    return {
        "temp_max_mean_c": mean_or_none(series["temp_max_c"]),
        "temp_min_mean_c": mean_or_none(series["temp_min_c"]),
        "precip_total_mm": round(sum(precip), 1) if precip else None,
        "pm25_mean": mean_or_none(series["pm25_mean"]),
        "eaqi_max": max_or_none(series["eaqi_max"]),
    }
