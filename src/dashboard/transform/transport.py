"""Transport rows to per-line totals, weekday means and daily totals."""

from datetime import date


def pivot_by_line(rows: list[dict], line_ids: list[str], dates: list[str]) -> dict[str, list]:
    index = {(r["line_id"], r["date"]): r["disruptions"] for r in rows}
    return {lid: [index.get((lid, d)) for d in dates] for lid in line_ids}


def total_by_line(series: dict[str, list]) -> dict[str, int]:
    return {lid: sum(v for v in values if v is not None) for lid, values in series.items()}


def daily_totals(series: dict[str, list]) -> list[int | None]:
    columns = zip(*series.values(), strict=True) if series else []
    result = []
    for column in columns:
        valid = [v for v in column if v is not None]
        result.append(sum(valid) if valid else None)
    return result


def mean_by_weekday(dates: list[str], totals: list) -> list[float | None]:
    buckets: list[list] = [[] for _ in range(7)]
    for day, total in zip(dates, totals, strict=True):
        if total is not None:
            buckets[date.fromisoformat(day).weekday()].append(total)
    return [sum(b) / len(b) if b else None for b in buckets]


def summarize_transport(series: dict[str, list], dates: list[str]) -> dict:
    by_line = total_by_line(series)
    daily = daily_totals(series)
    return {
        "total": sum(by_line.values()),
        "total_by_line": by_line,
        "daily_total": daily,
        "weekday_mean": mean_by_weekday(dates, daily),
    }
