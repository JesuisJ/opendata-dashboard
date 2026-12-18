from datetime import UTC, datetime, timedelta

import pytest

from dashboard import bikes_flow
from dashboard.bikes_flow import build_live_bikes

FEED = 1797571200
FEED_TIME = datetime.fromtimestamp(FEED, UTC)
RAW = {
    "information": {"lastUpdatedOther": FEED, "data": {"stations": []}},
    "status": {"lastUpdatedOther": FEED, "data": {"stations": []}},
}


def patch_flow(monkeypatch):
    monkeypatch.setattr(bikes_flow, "fetch_velib", lambda get_json: RAW)
    monkeypatch.setattr(bikes_flow, "_load_raw", lambda raw_dir: RAW)
    monkeypatch.setattr(bikes_flow, "join_stations", lambda info, status: ([], 0))


def test_stale_feed_fails_naming_velib_and_age(monkeypatch):
    patch_flow(monkeypatch)
    now = FEED_TIME + timedelta(hours=25)
    with pytest.raises(ValueError, match=r"velib.*25h"):
        build_live_bikes(None, None, False, "x", now)


def test_fresh_feed_passes_freshness_check(monkeypatch):
    patch_flow(monkeypatch)
    now = FEED_TIME + timedelta(hours=1)
    with pytest.raises(ValueError, match="no usable stations"):
        build_live_bikes(None, None, False, "x", now)


def test_cache_mode_skips_freshness_check(monkeypatch):
    patch_flow(monkeypatch)
    now = FEED_TIME + timedelta(days=30)
    with pytest.raises(ValueError, match="no usable stations"):
        build_live_bikes(None, None, True, "x", now)
