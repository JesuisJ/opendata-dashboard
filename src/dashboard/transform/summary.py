"""Weather city summary: means, maxima and EAQI bands."""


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


# Upper bounds (inclusive) of the EAQI bands. Source: design doc section 4-1.
EAQI_BANDS = (
    ("good", 20),
    ("fair", 40),
    ("moderate", 60),
    ("poor", 80),
    ("very_poor", 100),
)
EAQI_LAST_BAND = "extremely_poor"


# Reference implementation of the EAQI band rule mirrored in site/js/charts_weather.js.
# Not used by the pipeline; tests pin the shared rule.
def eaqi_band(value) -> str | None:
    """Band key for an EAQI value; None for None. Edges belong to the lower band."""
    if value is None:
        return None
    for key, upper in EAQI_BANDS:
        if value <= upper:
            return key
    return EAQI_LAST_BAND


def count_bands(values: list) -> dict[str, int]:
    """Days per band, all six keys present, None skipped."""
    counts = {key: 0 for key, _ in EAQI_BANDS}
    counts[EAQI_LAST_BAND] = 0
    for v in values:
        band = eaqi_band(v)
        if band is not None:
            counts[band] += 1
    return counts
