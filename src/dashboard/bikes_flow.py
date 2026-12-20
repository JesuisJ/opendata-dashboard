"""Build the bikes section: DEMO stations or one real Vélib' snapshot."""

from datetime import UTC, datetime
from pathlib import Path

from dashboard.demo.bikes import make_demo_station_rows
from dashboard.fetch.raw_store import load_raw, save_raw, wrap_raw
from dashboard.fetch.velib import INFORMATION_URL, STATUS_URL, fetch_velib
from dashboard.render.view import build_bikes_section
from dashboard.transform.bikes import summarize_snapshot, top_stations
from dashboard.transform.bikes_checks import check_snapshot
from dashboard.transform.mobility_rows import validate_station_rows
from dashboard.transform.velib import join_stations

RAW_SOURCES = (
    ("information", "velib-station-information", INFORMATION_URL),
    ("status", "velib-station-status", STATUS_URL),
)


def _section(rows: list[dict], as_of: str, excluded: int, demo: bool) -> dict:
    validate_station_rows(rows)
    return build_bikes_section(as_of, excluded, summarize_snapshot(rows), top_stations(rows), demo)


def build_demo_bikes(stations: list[dict], day: str, generated_at: str) -> dict:
    return _section(make_demo_station_rows(stations, day), generated_at, 0, True)


def _raw_path(raw_dir: Path, source: str) -> Path:
    return Path(raw_dir) / source / "paris.json"


def _save_raw(raw_dir: Path, raw: dict, fetched_at: str) -> None:
    for key, source, url in RAW_SOURCES:
        save_raw(_raw_path(raw_dir, source), wrap_raw(source, "paris", url, raw[key], fetched_at))


def _load_raw(raw_dir: Path) -> dict:
    return {key: load_raw(_raw_path(raw_dir, source))["payload"] for key, source, _ in RAW_SOURCES}


def _iso(seconds: int) -> str:
    return datetime.fromtimestamp(seconds, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


MAX_FEED_AGE_SECONDS = 24 * 3600


def _check_fresh(feed_seconds: int, now_utc: datetime | None) -> None:
    now = now_utc or datetime.now(UTC)
    age = int(now.timestamp()) - feed_seconds
    if age > MAX_FEED_AGE_SECONDS:
        raise ValueError(f"velib: status feed is {age // 3600}h old (limit 24h)")


def build_live_bikes(
    get_json,
    raw_dir: Path | None,
    use_cache: bool,
    fetched_at: str,
    now_utc: datetime | None = None,
) -> dict:
    if use_cache:
        raw = _load_raw(raw_dir)
    else:
        raw = fetch_velib(get_json)
        if raw_dir is not None:
            _save_raw(raw_dir, raw, fetched_at)
        _check_fresh(raw["status"]["lastUpdatedOther"], now_utc)
    rows, excluded = join_stations(raw["information"], raw["status"])
    if not rows:
        raise ValueError("velib: no usable stations after exclusion rules")
    section = _section(rows, _iso(raw["status"]["lastUpdatedOther"]), excluded, False)
    check_snapshot(section["summary"], section["excluded_stations"])
    return section
