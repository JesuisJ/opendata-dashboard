import json
from pathlib import Path

import pytest

from dashboard.config import load_lines, load_sources, load_stations

CONFIG = Path(__file__).resolve().parents[1] / "config"


def write(tmp_path, data):
    p = tmp_path / "x.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return p


def test_real_configs_load():
    assert load_sources(CONFIG / "sources.json")["transport"] == "demo"
    assert len(load_lines(CONFIG / "transport_lines.json")) == 7
    assert len(load_stations(CONFIG / "demo_bike_stations.json")) == 5


def test_sources_invalid_mode(tmp_path):
    p = write(
        tmp_path, {"weather": "live", "transport": "fake", "bikes": "demo", "mobility": "demo"}
    )
    with pytest.raises(ValueError):
        load_sources(p)


def test_sources_missing_key(tmp_path):
    with pytest.raises(ValueError):
        load_sources(write(tmp_path, {"weather": "live"}))


def test_lines_missing_key_and_duplicate(tmp_path):
    with pytest.raises(ValueError):
        load_lines(write(tmp_path, [{"id": "a", "mode": "metro"}]))
    dup = {"id": "a", "mode": "metro", "code": "1"}
    with pytest.raises(ValueError):
        load_lines(write(tmp_path, [dup, dup]))


def test_stations_bad_capacity(tmp_path):
    with pytest.raises(ValueError):
        load_stations(write(tmp_path, [{"id": "a", "capacity": 0}]))
