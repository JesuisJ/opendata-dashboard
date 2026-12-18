"""Row-format checks shared by DEMO and real data (replacement contract)."""


def _check_count(value, label: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{label}: expected integer >= 0, got {value!r}")


def _check_unique(seen: set, key: tuple) -> None:
    if key in seen:
        raise ValueError(f"duplicate row: {key}")
    seen.add(key)


def validate_transport_rows(rows: list[dict], line_ids: set[str]) -> None:
    seen: set = set()
    for row in rows:
        if set(row) != {"line_id", "date", "disruptions"}:
            raise ValueError(f"transport row keys invalid: {sorted(row)}")
        if row["line_id"] not in line_ids:
            raise ValueError(f"unknown line: {row['line_id']!r}")
        _check_count(row["disruptions"], "disruptions")
        _check_unique(seen, (row["line_id"], row["date"]))


def _check_text(value, label: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: expected non-empty string, got {value!r}")


def validate_station_rows(rows: list[dict]) -> None:
    """Station snapshot rows: DEMO and real data must both pass this contract."""
    seen: set = set()
    for row in rows:
        if set(row) != {"id", "name", "capacity", "mechanical", "ebike", "docks"}:
            raise ValueError(f"station row keys invalid: {sorted(row)}")
        _check_text(row["id"], "id")
        _check_text(row["name"], "name")
        for key in ("capacity", "mechanical", "ebike", "docks"):
            _check_count(row[key], key)
        if row["capacity"] <= 0:
            raise ValueError(f"capacity must be > 0: {row['id']}")
        _check_unique(seen, (row["id"],))
