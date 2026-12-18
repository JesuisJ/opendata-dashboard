"""Bike rows to fill rates and latest snapshot."""


def pivot_by_station(rows: list[dict], station_ids: list[str], dates: list[str]) -> dict[str, dict]:
    index = {(r["station_id"], r["date"]): r for r in rows}
    series = {}
    for sid in station_ids:
        found = [index.get((sid, d)) for d in dates]
        series[sid] = {
            "mechanical": [r["mechanical"] if r else None for r in found],
            "ebike": [r["ebike"] if r else None for r in found],
        }
    return series


def fill_rate(bikes: int | None, capacity: int) -> float | None:
    if bikes is None:
        return None
    return bikes / capacity


def _mean_fill_rate(entry: dict, capacity: int) -> float | None:
    rates = []
    for mech, ebike in zip(entry["mechanical"], entry["ebike"], strict=True):
        if mech is not None and ebike is not None:
            rates.append(fill_rate(mech + ebike, capacity))
    return sum(rates) / len(rates) if rates else None


def fill_rate_daily(entry: dict, capacity: int) -> list[float | None]:
    """Per-date fill rate (0-1) for one station; None where either count is missing."""
    return [
        None if m is None or e is None else fill_rate(m + e, capacity)
        for m, e in zip(entry["mechanical"], entry["ebike"], strict=True)
    ]


def latest_snapshot(series: dict, dates: list[str]) -> dict:
    if not dates:
        return {}
    return {
        sid: {"mechanical": e["mechanical"][-1], "ebike": e["ebike"][-1]}
        for sid, e in series.items()
    }


def summarize_bikes(series: dict, stations: list[dict], dates: list[str]) -> dict:
    return {
        "fill_rate_mean": {
            s["id"]: _mean_fill_rate(series[s["id"]], s["capacity"]) for s in stations
        },
        "fill_rate_daily": {
            s["id"]: fill_rate_daily(series[s["id"]], s["capacity"]) for s in stations
        },
        "latest": latest_snapshot(series, dates),
    }
