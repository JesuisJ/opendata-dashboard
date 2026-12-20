"""Daily history records: build, validate, add (first value wins), cut to a window."""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from dashboard.store.history_file import FIELDS

LOCAL_TIMEZONE = "Europe/Paris"
TEXT_FIELDS = ("date", "as_of")
SUMMARY_FIELDS = (
    "stations",
    "bikes",
    "mechanical",
    "ebike",
    "docks",
    "empty_stations",
    "full_stations",
    "partial_stations",
)


def local_date_of(as_of: str) -> str:
    """Paris calendar date of a UTC feed time such as 2026-12-18T05:20:00Z."""
    moment = datetime.fromisoformat(as_of.replace("Z", "+00:00"))
    return moment.astimezone(ZoneInfo(LOCAL_TIMEZONE)).date().isoformat()


def make_daily_record(section: dict, local_date: str) -> dict:
    record = {"date": local_date, "as_of": section["as_of"]}
    record.update({k: section["summary"][k] for k in SUMMARY_FIELDS})
    record["excluded_stations"] = section["excluded_stations"]
    return record


def _check_record(record: object) -> None:
    if not isinstance(record, dict) or tuple(record) != FIELDS:
        raise ValueError("history: record fields do not match the schema")
    for key in TEXT_FIELDS:
        if not isinstance(record[key], str):
            raise ValueError(f"history: {key} must be a string")
    for key in FIELDS[2:]:
        value = record[key]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"history: {key} must be a non-negative integer")
    try:
        date.fromisoformat(record["date"])
    except ValueError as exc:
        raise ValueError(f"history: bad date {record['date']!r}") from exc
    _check_totals(record)


def _check_totals(record: dict) -> None:
    if record["bikes"] != record["mechanical"] + record["ebike"]:
        raise ValueError("history: bikes must equal mechanical + ebike")
    for key in ("empty_stations", "full_stations", "partial_stations"):
        if record[key] > record["stations"]:
            raise ValueError(f"history: {key} exceeds stations")


def validate_history(records: list[dict]) -> None:
    seen = set()
    for record in records:
        _check_record(record)
        if record["date"] in seen:
            raise ValueError(f"history: duplicate date {record['date']}")
        seen.add(record["date"])


def add_first_wins(records: list[dict], record: dict) -> list[dict]:
    """Add the record unless its date exists already (the first value of a day stays)."""
    if any(r["date"] == record["date"] for r in records):
        return list(records)
    return sorted([*records, record], key=lambda r: r["date"])


def last_days(records: list[dict], today: date, days: int) -> list[dict]:
    """Records of the `days` days ending at `today` (inclusive), oldest first."""
    first = (today - timedelta(days=days - 1)).isoformat()
    last = today.isoformat()
    return sorted((r for r in records if first <= r["date"] <= last), key=lambda r: r["date"])
