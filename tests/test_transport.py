from dashboard.transform.transport import (
    daily_totals,
    mean_by_weekday,
    pivot_by_line,
    summarize_transport,
    total_by_line,
)

DATES = ["2026-12-14", "2026-12-15", "2026-12-16"]  # Mon, Tue, Wed
ROWS = [
    {"line_id": "a", "date": "2026-12-14", "disruptions": 2},
    {"line_id": "a", "date": "2026-12-15", "disruptions": 4},
    {"line_id": "b", "date": "2026-12-14", "disruptions": 1},
]


def test_pivot_fills_none():
    s = pivot_by_line(ROWS, ["a", "b"], DATES)
    assert s == {"a": [2, 4, None], "b": [1, None, None]}


def test_totals_ignore_none():
    s = pivot_by_line(ROWS, ["a", "b"], DATES)
    assert total_by_line(s) == {"a": 6, "b": 1}


def test_daily_totals_none_when_all_none():
    s = pivot_by_line(ROWS, ["a", "b"], DATES)
    assert daily_totals(s) == [3, 4, None]


def test_weekday_mean_seven_slots_monday_first():
    out = mean_by_weekday(DATES, [3, 4, None])
    assert len(out) == 7
    assert out[0] == 3 and out[1] == 4 and out[2] is None


def test_summary_keys():
    s = pivot_by_line(ROWS, ["a", "b"], DATES)
    summ = summarize_transport(s, DATES)
    assert summ["total"] == 7
    assert len(summ["weekday_mean"]) == 7
