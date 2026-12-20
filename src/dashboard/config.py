"""Read config files and check required keys."""

import json
from pathlib import Path

VALID_MODES = {"live", "demo"}
SOURCE_KEYS = {"weather", "transport", "bikes", "mobility"}


def _read_json(path: Path):
    with Path(path).open(encoding="utf-8") as f:
        return json.load(f)


def _check_items(items, required: set[str], label: str) -> list[dict]:
    if not isinstance(items, list):
        raise ValueError(f"{label}: expected a list")
    seen = set()
    for item in items:
        missing = required - set(item)
        if missing:
            raise ValueError(f"{label}: missing keys {sorted(missing)}")
        if item["id"] in seen:
            raise ValueError(f"{label}: duplicate id {item['id']}")
        seen.add(item["id"])
    return items


def load_sources(path: Path) -> dict[str, str]:
    data = _read_json(path)
    if set(data) != SOURCE_KEYS:
        raise ValueError(f"sources: keys must be {sorted(SOURCE_KEYS)}")
    for key, mode in data.items():
        if mode not in VALID_MODES:
            raise ValueError(f"sources: invalid mode {mode!r} for {key}")
    return data


def load_lines(path: Path) -> list[dict]:
    return _check_items(_read_json(path), {"id", "mode", "code"}, "lines")


def load_stations(path: Path) -> list[dict]:
    stations = _check_items(_read_json(path), {"id", "capacity"}, "stations")
    for s in stations:
        if not isinstance(s["capacity"], int) or s["capacity"] <= 0:
            raise ValueError(f"stations: invalid capacity for {s['id']}")
    return stations


def load_cities(path: Path) -> list[dict]:
    return _check_items(_read_json(path), {"id", "lat", "lon", "timezone"}, "cities")
