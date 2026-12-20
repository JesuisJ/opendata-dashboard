import json
from datetime import date, timedelta
from pathlib import Path

import pytest

from dashboard.demo.mobility import make_demo_mobility_rows
from dashboard.mobility_flow import build_demo_mobility
from dashboard.render.view import build_mobility_section
from dashboard.transform.mobility_counts import (
    LEAD_DAYS,
    MODES,
    parse_rows,
    summarize_mobility,
)

FIX = Path(__file__).resolve().parent / "fixtures" / "paris_counts" / "raw.json"
TODAY = date(2026, 12, 18)


def rows_for(days, bikes=200_000, cars=400_000):
    out = []
    for d in days:
        out.append({"day": d, "mode": "Vélos", "total": bikes})
        out.append({"day": d, "mode": "Véhicules légers < 3,5t", "total": cars})
    return out


def iso_days(first_back, last_back):
    return [(TODAY - timedelta(days=n)).isoformat() for n in range(first_back, last_back - 1, -1)]


def test_parse_sums_per_date_and_mode_id():
    days = parse_rows(rows_for(["2026-12-01"]))
    assert days == {"2026-12-01": {"bikes": 200_000, "cars": 400_000}}


def test_malformed_dates_are_dropped():
    rows = rows_for(["2026-12-01"]) + [
        {"day": "0001-01-02", "mode": "Vélos", "total": 5},
        {"day": "garbage", "mode": "Vélos", "total": 5},
        {"day": None, "mode": "Vélos", "total": 5},
    ]
    assert list(parse_rows(rows)) == ["2026-12-01"]


@pytest.mark.parametrize(
    "bad",
    [[], None, [{"day": "2026-12-01"}], [{"day": "2026-12-01", "mode": "Métro", "total": 1}]]
    + [[{"day": "2026-12-01", "mode": "Vélos", "total": -1}]]
    + [[{"day": "2026-12-01", "mode": "Vélos", "total": "5"}]],
)
def test_broken_shapes_raise(bad):
    with pytest.raises(ValueError):
        parse_rows(bad)


def test_today_is_cut_and_window_ends_yesterday():
    rows = rows_for(iso_days(40, 0))  # includes today and days older than the lead-in
    result = summarize_mobility(rows, TODAY)
    assert len(result["dates"]) == 30
    assert result["dates"][-1] == "2026-12-17" and "2026-12-18" not in result["dates"]
    assert result["dates"][0] == "2026-11-18"


def test_series_has_every_mode_and_nulls_for_missing_days():
    rows = rows_for([d for d in iso_days(37, 1) if d != "2026-12-11"])
    result = summarize_mobility(rows, TODAY)
    assert list(result["series"]) == list(MODES)
    i = result["dates"].index("2026-12-11")
    assert result["series"]["bikes"][i] is None and result["series"]["cars"][i] is None
    assert result["series"]["bikes"][i + 1] == 200_000 and result["series"]["vans"][i] is None


def test_incomplete_day_is_flagged_and_nulled():
    rows = rows_for(iso_days(37, 1))
    for r in rows:
        if r["day"] == "2026-12-11":
            r["total"] = 6_833 if r["mode"] == "Vélos" else 10_000
    result = summarize_mobility(rows, TODAY)
    i = result["dates"].index("2026-12-11")
    assert result["series"]["bikes"][i] is None and result["series"]["cars"][i] is None
    assert result["flagged"] == [{"date": "2026-12-11", "total": 16_833, "reference": 600_000}]


def test_day_at_half_of_median_is_kept():
    rows = rows_for(iso_days(37, 1))
    for r in rows:
        if r["day"] == "2026-12-11":
            r["total"] //= 2
    result = summarize_mobility(rows, TODAY)
    assert result["flagged"] == []


def test_flagged_day_does_not_poison_the_baseline():
    rows = rows_for(iso_days(37, 1))
    for r in rows:
        if r["day"] in ("2026-12-10", "2026-12-11"):
            r["total"] = 1
    flagged = [f["date"] for f in summarize_mobility(rows, TODAY)["flagged"]]
    assert flagged == ["2026-12-10", "2026-12-11"]


def test_no_usable_day_raises():
    with pytest.raises(ValueError):
        summarize_mobility(rows_for(["2025-01-01"]), TODAY)


def test_real_fixture_gaps_become_nulls():
    rows = json.loads(FIX.read_text(encoding="utf-8"))["results"]
    result = summarize_mobility(rows, TODAY)
    bikes = dict(zip(result["dates"], result["series"]["bikes"], strict=True))
    assert bikes["2026-12-11"] is None and bikes["2026-11-20"] is None
    assert bikes["2026-12-17"] == 275_786 and bikes["2026-12-10"] == 229_539
    assert result["flagged"] == []


def test_demo_section_is_marked_demo_and_has_a_flagged_day():
    section = build_demo_mobility(date(2026, 12, 17))
    assert section["demo"] is True and section["source"] == "demo-mobility"
    assert len(section["dates"]) == 30 and section["dates"][-1] == "2026-12-16"
    assert len(section["flagged_days"]) == 1
    flagged = section["flagged_days"][0]["date"]
    assert section["series"]["bikes"][section["dates"].index(flagged)] is None


def test_demo_rows_cover_window_plus_lead_and_are_deterministic():
    a = make_demo_mobility_rows(date(2026, 12, 17), 30, LEAD_DAYS)
    assert a == make_demo_mobility_rows(date(2026, 12, 17), 30, LEAD_DAYS)
    assert len({r["day"] for r in a}) == 30 + LEAD_DAYS


def test_section_shape():
    summary = {"dates": ["2026-12-01"], "series": {"bikes": [1]}, "flagged": []}
    section = build_mobility_section(summary, False)
    assert section["demo"] is False and section["source"] == "paris-multimodal-counts"
    assert section["provider"] == "Ville de Paris" and section["license"] == "ODbL"
    assert section["modes"] == ["bikes"] and section["flagged_days"] == []
    assert section["dataset"] == "comptage-multimodal-comptages"
