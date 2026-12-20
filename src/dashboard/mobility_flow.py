"""Build the mobility section: DEMO rows or real Paris multimodal counts."""

from datetime import date, timedelta
from pathlib import Path

from dashboard.demo.mobility import make_demo_mobility_rows
from dashboard.fetch.paris_counts import BASE_URL, fetch_paris_counts
from dashboard.fetch.raw_store import load_raw, save_raw, wrap_raw
from dashboard.render.view import build_mobility_section
from dashboard.transform.mobility_counts import LEAD_DAYS, summarize_mobility

WINDOW_DAYS = 30
RAW_SOURCE = "paris-multimodal-counts"


def _section(rows: list, today: date, demo: bool) -> dict:
    return build_mobility_section(summarize_mobility(rows, today, WINDOW_DAYS), demo)


def build_demo_mobility(today: date) -> dict:
    return _section(make_demo_mobility_rows(today, WINDOW_DAYS, LEAD_DAYS), today, True)


def _raw_path(raw_dir: Path) -> Path:
    return Path(raw_dir) / RAW_SOURCE / "paris.json"


def build_live_mobility(
    get_json, raw_dir: Path | None, use_cache: bool, today: date, fetched_at: str
) -> dict:
    """`today` is the Paris-local date; the last day used is yesterday."""
    if use_cache:
        raw = load_raw(_raw_path(raw_dir))["payload"]
    else:
        start = today - timedelta(days=WINDOW_DAYS + LEAD_DAYS)
        raw = fetch_paris_counts(get_json, start, today)
        if raw_dir is not None:
            save_raw(_raw_path(raw_dir), wrap_raw(RAW_SOURCE, "paris", BASE_URL, raw, fetched_at))
    return _section(raw["results"], today, False)
