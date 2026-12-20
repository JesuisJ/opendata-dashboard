"""Connect the steps in order: fetch (or cache) -> transform -> view -> write."""

import argparse
import sys
import time
from datetime import UTC, date, datetime
from pathlib import Path

from dashboard.bikes_flow import build_demo_bikes, build_live_bikes
from dashboard.config import load_cities, load_lines, load_sources, load_stations
from dashboard.demo.bikes_history import make_demo_history
from dashboard.demo.weather import make_demo_weather_rows
from dashboard.fetch.http import get_json as http_get_json
from dashboard.fetch.open_meteo import build_air_url, build_weather_url, fetch_city
from dashboard.fetch.raw_store import load_raw, save_raw, wrap_raw
from dashboard.history_flow import build_bikes_history
from dashboard.mobility_flow import build_demo_mobility, build_live_mobility
from dashboard.render.view import (
    build_bikes_history_section,
    build_city_view,
    build_dashboard,
    build_transport_section,
    build_weather_section,
)
from dashboard.render.write_json import write_json
from dashboard.sources import supply_transport_rows
from dashboard.transform.daily import air_daily_rows, merge_rows, weather_daily_rows
from dashboard.transform.mobility_rows import validate_transport_rows
from dashboard.transform.summary import summarize_city
from dashboard.transform.transport import pivot_by_line, summarize_transport
from dashboard.transform.validate import validate_air, validate_weather
from dashboard.transform.window import keep_complete_days, local_today, window_dates

DEMO_TODAY = date(2026, 12, 17)
DEMO_GENERATED_AT = "2026-12-17T00:00:00Z"
WINDOW_DAYS = 30
PAST_DAYS = WINDOW_DAYS + 1  # today is incomplete, so ask for one extra day
REQUEST_GAP_SECONDS = 1.0
TRANSPORT_TIMEZONE = "Europe/Paris"
RAW_SOURCES = (("weather", "open-meteo-weather"), ("air", "open-meteo-air-quality"))


def build_demo_weather(cities: list[dict], dates: list[str]) -> dict:
    views = []
    for city in cities:
        rows = make_demo_weather_rows(city["id"], dates)
        view = build_city_view(city, dates, rows, {})
        view["summary"] = summarize_city(view["series"])
        views.append(view)
    return build_weather_section(views, True)


def build_transport(mode: str, lines: list[dict], dates: list[str]) -> dict:
    rows, demo = supply_transport_rows(mode, lines, dates)
    ids = [x["id"] for x in lines]
    validate_transport_rows(rows, set(ids))
    series = pivot_by_line(rows, ids, dates)
    return build_transport_section(lines, dates, series, summarize_transport(series, dates), demo)


def process_city(city: dict, raw: dict, today: date, days: int) -> dict:
    """Validate one city's raw payloads and build its weather view."""
    validate_weather(raw["weather"])
    validate_air(raw["air"])
    rows = merge_rows(weather_daily_rows(raw["weather"]), air_daily_rows(raw["air"]))
    rows = keep_complete_days(rows, today, days)
    view = build_city_view(city, window_dates(today, days), rows, {})
    view["summary"] = summarize_city(view["series"])
    return view


def throttled(get_json, sleep, gap: float = REQUEST_GAP_SECONDS):
    """Wrap get_json so every request after the first waits `gap` seconds."""
    state = {"first": True}

    def wrapper(url: str):
        if not state["first"]:
            sleep(gap)
        state["first"] = False
        return get_json(url)

    return wrapper


def _raw_path(raw_dir: Path, source: str, city_id: str) -> Path:
    return Path(raw_dir) / source / f"{city_id}.json"


def _save_city_raw(raw_dir: Path, city: dict, raw: dict, fetched_at: str) -> None:
    urls = {"weather": build_weather_url, "air": build_air_url}
    for key, source in RAW_SOURCES:
        url = urls[key](city, PAST_DAYS)
        record = wrap_raw(source, city["id"], url, raw[key], fetched_at)
        save_raw(_raw_path(raw_dir, source, city["id"]), record)


def _load_city_raw(raw_dir: Path, city: dict) -> dict:
    return {
        key: load_raw(_raw_path(raw_dir, source, city["id"]))["payload"]
        for key, source in RAW_SOURCES
    }


def build_live_weather(cities, now_utc, get_json, raw_dir, use_cache: bool) -> dict:
    fetched_at = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    views = []
    for city in cities:
        if use_cache:
            raw = _load_city_raw(raw_dir, city)
        else:
            raw = fetch_city(city, get_json, PAST_DAYS)
            if raw_dir is not None:
                _save_city_raw(raw_dir, city, raw, fetched_at)
        today = local_today(city["timezone"], now_utc)
        views.append(process_city(city, raw, today, WINDOW_DAYS))
    return build_weather_section(views, False)


def run_demo(config_dir: Path, out_dir: Path) -> Path:
    dates = window_dates(DEMO_TODAY, WINDOW_DAYS)
    sections = {
        "weather": build_demo_weather(load_cities(config_dir / "cities.json"), dates),
        "transport": build_transport(
            "demo", load_lines(config_dir / "transport_lines.json"), dates
        ),
        "bikes": build_demo_bikes(
            load_stations(config_dir / "demo_bike_stations.json"),
            DEMO_TODAY.isoformat(),
            DEMO_GENERATED_AT,
        ),
    }
    stations = load_stations(config_dir / "demo_bike_stations.json")
    history = make_demo_history(stations, DEMO_TODAY)
    sections["bikes_history"] = build_bikes_history_section(history, True)
    sections["mobility"] = build_demo_mobility(DEMO_TODAY)
    data = build_dashboard(sections, DEMO_GENERATED_AT, WINDOW_DAYS)
    path = Path(out_dir) / "data" / "demo" / "dashboard.json"
    write_json(path, data)
    return path


def build_bikes(modes, config_dir, request, raw_dir, use_cache, now_utc) -> dict:
    if modes["bikes"] == "demo":
        stations = load_stations(config_dir / "demo_bike_stations.json")
        day = now_utc.date().isoformat()
        return build_demo_bikes(stations, day, now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"))
    fetched_at = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    return build_live_bikes(request, raw_dir, use_cache, fetched_at, now_utc)


def build_mobility(modes, request, raw_dir, use_cache, now_utc) -> dict:
    today = local_today(TRANSPORT_TIMEZONE, now_utc)
    if modes["mobility"] == "demo":
        return build_demo_mobility(today)
    fetched_at = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    return build_live_mobility(request, raw_dir, use_cache, today, fetched_at)


def add_history(sections: dict, history: tuple | None, today: date) -> None:
    """Add bikes_history for real bike data only. DEMO is never stored."""
    if history is None or sections["bikes"]["demo"] is not False:
        return
    records = build_bikes_history(history[0], history[1], sections["bikes"], today)
    sections["bikes_history"] = build_bikes_history_section(records, False)


def run_live(
    config_dir, out_dir, get_json, now_utc, raw_dir, use_cache, sleep, history=None
) -> Path:
    modes = load_sources(config_dir / "sources.json")
    cities = load_cities(config_dir / "cities.json")
    request = get_json if use_cache else throttled(get_json, sleep)
    weather = build_live_weather(cities, now_utc, request, raw_dir, use_cache)
    today = local_today(TRANSPORT_TIMEZONE, now_utc)
    dates = window_dates(today, WINDOW_DAYS)
    lines = load_lines(config_dir / "transport_lines.json")
    sections = {
        "weather": weather,
        "transport": build_transport(modes["transport"], lines, dates),
        "bikes": build_bikes(modes, config_dir, request, raw_dir, use_cache, now_utc),
        "mobility": build_mobility(modes, request, raw_dir, use_cache, now_utc),
    }
    add_history(sections, history, today)
    generated_at = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    path = Path(out_dir) / "data" / "dashboard.json"
    write_json(path, build_dashboard(sections, generated_at, WINDOW_DAYS))
    return path


def run(
    config_dir: Path,
    out_dir: Path,
    get_json,
    now_utc,
    demo: bool = False,
    *,
    raw_dir: Path | None = None,
    use_cache: bool = False,
    sleep=time.sleep,
    history: tuple | None = None,
) -> Path:
    """Run the whole pipeline.

    dashboard.json is written only if every step succeeds (raw files may already be saved).
    """
    config_dir = Path(config_dir)
    if demo:
        return run_demo(config_dir, out_dir)
    raw_dir = None if raw_dir is None else Path(raw_dir)
    return run_live(config_dir, out_dir, get_json, now_utc, raw_dir, use_cache, sleep, history)


def main(
    argv: list[str] | None = None, *, get_json=http_get_json, now_utc=None, sleep=time.sleep
) -> int:
    parser = argparse.ArgumentParser(prog="dashboard")
    parser.add_argument("--out", default="_site")
    parser.add_argument("--config", default="config")
    parser.add_argument("--raw-dir", default="build/raw")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--use-cache", action="store_true", help="read raw files, no requests")
    parser.add_argument("--history-in", help="directory with stored history (needs --history-out)")
    parser.add_argument("--history-out", help="directory to write history files into")
    args = parser.parse_args(argv)
    if bool(args.history_in) != bool(args.history_out):
        parser.error("--history-in and --history-out must be given together")
    history = (Path(args.history_in), Path(args.history_out)) if args.history_in else None
    now = now_utc or datetime.now(UTC)
    try:
        path = run(
            Path(args.config),
            Path(args.out),
            get_json,
            now,
            demo=args.demo,
            raw_dir=Path(args.raw_dir),
            use_cache=args.use_cache,
            sleep=sleep,
            history=history,
        )
    except (NotImplementedError, ValueError, OSError, RuntimeError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
