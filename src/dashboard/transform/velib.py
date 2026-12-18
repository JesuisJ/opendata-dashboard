"""Join Vélib' station_information and station_status into clean station rows.

Exclusion rule (counted in `excluded`, never silently dropped):
- not installed or not renting (is_installed / is_renting is not 1)
- last_reported older than STALE_SECONDS before the feed time (lastUpdatedOther)
- no matching station_information, capacity <= 0, or unreadable bike counts
"""

STALE_SECONDS = 24 * 3600


def _bike_counts(types) -> tuple[int, int] | None:
    """Read GBFS `num_bikes_available_types` (list of single-key dicts) as (mechanical, ebike)."""
    if not isinstance(types, list):
        return None
    merged: dict = {}
    for item in types:
        if isinstance(item, dict):
            merged.update(item)
    values = (merged.get("mechanical"), merged.get("ebike"))
    for v in values:
        if isinstance(v, bool) or not isinstance(v, int) or v < 0:
            return None
    return values


def _is_active(status: dict, as_of: int) -> bool:
    if status.get("is_installed") != 1 or status.get("is_renting") != 1:
        return False
    reported = status.get("last_reported")
    if isinstance(reported, bool) or not isinstance(reported, int):
        return False
    return reported >= as_of - STALE_SECONDS


def _station_row(info: dict | None, status: dict, as_of: int) -> dict | None:
    """One clean row, or None when the station must be excluded."""
    if info is None or not _is_active(status, as_of):
        return None
    capacity = info.get("capacity")
    counts = _bike_counts(status.get("num_bikes_available_types"))
    if counts is None or isinstance(capacity, bool) or not isinstance(capacity, int):
        return None
    if capacity <= 0:
        return None
    mechanical, ebike = counts
    docks = status.get("num_docks_available")
    if isinstance(docks, bool) or not isinstance(docks, int) or docks < 0:
        return None
    name = str(info.get("name", "")).strip()
    return {
        "id": str(info["station_id"]),
        "name": name or str(info["station_id"]),
        "capacity": capacity,
        "mechanical": mechanical,
        "ebike": ebike,
        "docks": docks,
    }


def join_stations(information: dict, status: dict) -> tuple[list[dict], int]:
    """Return (clean station rows, number of excluded stations in station_status)."""
    as_of = status["lastUpdatedOther"]
    infos = {str(s.get("station_id")): s for s in information["data"]["stations"]}
    rows, excluded = [], 0
    for item in status["data"]["stations"]:
        row = _station_row(infos.get(str(item.get("station_id"))), item, as_of)
        if row is None:
            excluded += 1
        else:
            rows.append(row)
    return rows, excluded
