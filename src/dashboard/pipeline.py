"""Connect the steps in order. DEMO path only; live path is under development."""

import argparse
import sys
from datetime import date
from pathlib import Path

from dashboard.config import load_cities, load_lines, load_stations
from dashboard.demo.weather import make_demo_weather_rows
from dashboard.render.view import (
    build_bikes_section,
    build_city_view,
    build_dashboard,
    build_transport_section,
    build_weather_section,
)
from dashboard.render.write_json import write_json
from dashboard.sources import supply_bike_rows, supply_transport_rows
from dashboard.transform.bikes import pivot_by_station, summarize_bikes
from dashboard.transform.mobility_rows import validate_bike_rows, validate_transport_rows
from dashboard.transform.summary import summarize_city
from dashboard.transform.transport import pivot_by_line, summarize_transport
from dashboard.transform.window import window_dates

DEMO_TODAY = date(2026, 12, 17)
DEMO_GENERATED_AT = "2026-12-17T00:00:00Z"
WINDOW_DAYS = 30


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


def build_bikes(mode: str, stations: list[dict], dates: list[str]) -> dict:
    rows, demo = supply_bike_rows(mode, stations, dates)
    validate_bike_rows(rows, {s["id"]: s["capacity"] for s in stations})
    series = pivot_by_station(rows, [s["id"] for s in stations], dates)
    return build_bikes_section(
        stations, dates, series, summarize_bikes(series, stations, dates), demo
    )


def run(config_dir: Path, out_dir: Path, get_json, now_utc, demo: bool = False) -> Path:
    if not demo:
        raise NotImplementedError("live weather pipeline is under development (개발 예정)")
    config_dir = Path(config_dir)
    dates = window_dates(DEMO_TODAY, WINDOW_DAYS)
    sections = {
        "weather": build_demo_weather(load_cities(config_dir / "cities.json"), dates),
        "transport": build_transport(
            "demo", load_lines(config_dir / "transport_lines.json"), dates
        ),
        "bikes": build_bikes("demo", load_stations(config_dir / "demo_bike_stations.json"), dates),
    }
    data = build_dashboard(sections, DEMO_GENERATED_AT, WINDOW_DAYS)
    path = Path(out_dir) / "data" / "demo" / "dashboard.json"
    write_json(path, data)
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dashboard")
    parser.add_argument("--out", default="_site")
    parser.add_argument("--config", default="config")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args(argv)
    try:
        path = run(Path(args.config), Path(args.out), None, None, demo=args.demo)
    except (NotImplementedError, ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
