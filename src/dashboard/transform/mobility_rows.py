"""Row-format checks shared by DEMO and future real data (replacement contract)."""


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


def validate_bike_rows(rows: list[dict], capacities: dict[str, int]) -> None:
    seen: set = set()
    for row in rows:
        if set(row) != {"station_id", "date", "mechanical", "ebike"}:
            raise ValueError(f"bike row keys invalid: {sorted(row)}")
        if row["station_id"] not in capacities:
            raise ValueError(f"unknown station: {row['station_id']!r}")
        _check_count(row["mechanical"], "mechanical")
        _check_count(row["ebike"], "ebike")
        if row["mechanical"] + row["ebike"] > capacities[row["station_id"]]:
            raise ValueError(f"over capacity: {row['station_id']}")
        _check_unique(seen, (row["station_id"], row["date"]))
