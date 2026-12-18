"""Read and write the history files (velib/YYYY-MM.jsonl), one JSON object per line."""

import json
import os
from pathlib import Path

SUBDIR = "velib"
FIELDS = (
    "date",
    "as_of",
    "stations",
    "bikes",
    "mechanical",
    "ebike",
    "docks",
    "empty_stations",
    "full_stations",
    "partial_stations",
    "excluded_stations",
)


def _parse_file(path: Path) -> list[dict]:
    records = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"history: {path.name} line {number} is not JSON") from exc
    return records


def read_history(directory: Path) -> list[dict]:
    """All records, oldest file first. A missing directory is an error (never start empty)."""
    directory = Path(directory)
    if not directory.is_dir():
        raise FileNotFoundError(f"history: directory not found: {directory.name}")
    month_dir = directory / SUBDIR
    if not month_dir.is_dir():
        return []  # first run: the branch exists but holds no data yet
    records = []
    for path in sorted(month_dir.glob("*.jsonl")):
        records.extend(_parse_file(path))
    return records


def _month_text(records: list[dict]) -> str:
    lines = [json.dumps({k: r[k] for k in FIELDS}, ensure_ascii=False) for r in records]
    return "\n".join(lines) + "\n"


def _write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def write_month_files(directory: Path, records: list[dict]) -> None:
    """One file per month, sorted by date, fixed key order: same input, same bytes."""
    months: dict[str, list[dict]] = {}
    for record in sorted(records, key=lambda r: r["date"]):
        months.setdefault(record["date"][:7], []).append(record)
    for month, items in months.items():
        _write_atomic(Path(directory) / SUBDIR / f"{month}.jsonl", _month_text(items))
