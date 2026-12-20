"""Connect the history steps: read, validate, add today, write, cut to the window."""

from datetime import date
from pathlib import Path

from dashboard.store.history_file import read_history, write_month_files
from dashboard.transform.bikes_checks import check_against_previous, previous_day_record
from dashboard.transform.history import (
    add_first_wins,
    last_days,
    local_date_of,
    make_daily_record,
    validate_history,
)

HISTORY_DAYS = 30


def build_bikes_history(
    history_in: Path, history_out: Path, bikes_section: dict, today: date
) -> list[dict]:
    """Return the last 30 days. Any failure raises, so nothing half-written is published."""
    records = read_history(history_in)
    validate_history(records)
    record = make_daily_record(bikes_section, local_date_of(bikes_section["as_of"]))
    check_against_previous(record, previous_day_record(records, record["date"]))
    records = add_first_wins(records, record)
    validate_history(records)
    write_month_files(history_out, records)
    return last_days(records, today, HISTORY_DAYS)
