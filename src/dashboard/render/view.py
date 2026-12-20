"""Build the per-section structures of dashboard.json (schema_version 5)."""

SCHEMA_VERSION = 5
WEATHER_FIELDS = ("temp_max_c", "temp_min_c", "precip_mm", "pm25_mean", "eaqi_max")


def build_city_view(city: dict, dates: list[str], rows: list[dict], summary: dict) -> dict:
    by_date = {r["date"]: r for r in rows}
    series = {f: [by_date.get(d, {}).get(f) for d in dates] for f in WEATHER_FIELDS}
    return {"id": city["id"], "dates": dates, "series": series, "summary": summary}


def build_weather_section(cities_views: list[dict], demo: bool) -> dict:
    sources = ["demo-weather"] if demo else ["open-meteo-weather", "open-meteo-air-quality"]
    return {"demo": demo, "sources": sources, "cities": cities_views}


def build_transport_section(lines, dates, series, summary, demo: bool) -> dict:
    return {
        "demo": demo,
        "source": "demo-transport" if demo else "idfm-prim",
        "scope": "paris",
        "dates": dates,
        "lines": [{"id": x["id"], "mode": x["mode"], "code": x["code"]} for x in lines],
        "series": series,
        "summary": summary,
    }


def build_bikes_section(as_of: str, excluded: int, summary: dict, top: list, demo: bool) -> dict:
    """One current snapshot (no history). `as_of` is the feed time in UTC."""
    return {
        "demo": demo,
        "source": "demo-bikes" if demo else "gbfs-velib",
        "scope": "paris",
        "snapshot": "current",
        "as_of": as_of,
        "excluded_stations": excluded,
        "summary": summary,
        "top_stations": top,
    }


def build_bikes_history_section(records: list[dict], demo: bool) -> dict:
    """Daily summaries kept across runs (one per Paris day)."""
    return {
        "demo": demo,
        "source": "gbfs-velib-history",
        "days": len(records),
        "records": records,
    }


def build_mobility_section(summary: dict, demo: bool) -> dict:
    """Daily road/bike counts per mode for the last complete days (Ville de Paris, ODbL)."""
    return {
        "demo": demo,
        "source": "demo-mobility" if demo else "paris-multimodal-counts",
        "scope": "paris",
        "provider": "Ville de Paris",
        "license": "ODbL",
        "dataset": "comptage-multimodal-comptages",
        "dates": summary["dates"],
        "modes": list(summary["series"]),
        "series": summary["series"],
        "flagged_days": summary["flagged"],
    }


def build_dashboard(sections: dict, generated_at: str, window_days: int) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at": generated_at,
        "window_days": window_days,
        "sections": sections,
    }
