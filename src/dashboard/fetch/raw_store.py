"""Save and read raw API responses (for --use-cache). No network, no parsing of content."""

import json
from pathlib import Path


def wrap_raw(source: str, city_id: str, url: str, payload: dict, fetched_at: str) -> dict:
    return {
        "source": source,
        "city_id": city_id,
        "url": url,
        "fetched_at": fetched_at,
        "payload": payload,
    }


def save_raw(path: Path, record: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")


def load_raw(path: Path) -> dict:
    with Path(path).open(encoding="utf-8") as f:
        return json.load(f)
