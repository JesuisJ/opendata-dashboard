from datetime import date

import pytest

from dashboard.transform.history import (
    add_first_wins,
    last_days,
    local_date_of,
    make_daily_record,
    validate_history,
)
from test_history_file import rec

SECTION = {
    "as_of": "2026-12-18T05:20:00Z",
    "excluded_stations": 3,
    "summary": {
        "stations": 4,
        "bikes": 10,
        "mechanical": 9,
        "ebike": 1,
        "docks": 5,
        "empty_stations": 0,
        "full_stations": 0,
        "partial_stations": 4,
    },
}


def test_make_record_fields_and_order():
    record = make_daily_record(SECTION, "2026-12-18")
    assert list(record) == list(rec("2026-12-18"))
    assert record["bikes"] == 10 and record["excluded_stations"] == 3


def test_local_date_uses_paris_time():
    assert local_date_of("2026-12-17T23:30:00Z") == "2026-12-18"
    assert local_date_of("2026-07-17T22:30:00Z") == "2026-07-18"
    assert local_date_of("2026-12-18T05:20:00Z") == "2026-12-18"


def test_first_value_wins():
    records = [rec("2026-12-18", bikes=10)]
    out = add_first_wins(records, rec("2026-12-18", bikes=99))
    assert out == records


def test_add_new_day_sorted():
    out = add_first_wins([rec("2026-12-18")], rec("2026-12-17"))
    assert [r["date"] for r in out] == ["2026-12-17", "2026-12-18"]


def test_duplicate_date_is_error():
    with pytest.raises(ValueError, match="duplicate"):
        validate_history([rec("2026-12-18"), rec("2026-12-18")])


@pytest.mark.parametrize(
    "bad",
    [
        {"date": "2026-12-18"},
        {**rec("2026-12-18"), "bikes": "10"},
        {**rec("2026-12-18"), "bikes": True},
        {**rec("2026-12-18"), "bikes": -1},
        {**rec("2026-12-18"), "date": "18/12/2026"},
    ],
)
def test_invalid_record_is_error(bad):
    with pytest.raises(ValueError):
        validate_history([bad])


def test_last_days_window():
    records = [rec(d.isoformat()) for d in (date(2026, 11, 18), date(2026, 11, 19))]
    records.append(rec("2026-12-18"))
    out = last_days(records, date(2026, 12, 18), 30)
    assert [r["date"] for r in out] == ["2026-11-19", "2026-12-18"]


def test_bikes_must_equal_mechanical_plus_ebike():
    with pytest.raises(ValueError, match="mechanical"):
        validate_history([{**rec("2026-12-18"), "bikes": 11}])


def test_partial_stations_cannot_exceed_stations():
    with pytest.raises(ValueError, match="partial_stations"):
        validate_history([{**rec("2026-12-18"), "partial_stations": 5}])
