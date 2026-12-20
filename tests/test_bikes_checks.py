import pytest

from dashboard.transform.bikes_checks import (
    check_against_previous,
    check_snapshot,
    previous_day_record,
)

DAY1 = {"date": "2026-12-18", "as_of": "2026-12-18T21:34:02Z", "stations": 1392, "bikes": 16292,
        "mechanical": 10692, "ebike": 5600, "docks": 26366, "empty_stations": 52,
        "full_stations": 23, "partial_stations": 1317, "excluded_stations": 133}  # fmt: skip
DAY2 = {"date": "2026-12-19", "as_of": "2026-12-19T10:49:14Z", "stations": 1392, "bikes": 16948,
        "mechanical": 10987, "ebike": 5961, "docks": 25905, "empty_stations": 62,
        "full_stations": 18, "partial_stations": 1312, "excluded_stations": 133}  # fmt: skip


def snap(stations=1392, excluded=133, bikes=16292, ebike=5600):
    return {"stations": stations, "bikes": bikes, "ebike": ebike}, excluded


def test_real_observed_lines_pass():
    for rec in (DAY1, DAY2):
        check_snapshot(rec, rec["excluded_stations"])
    check_against_previous(DAY2, DAY1)


@pytest.mark.parametrize("size,ok", [(999, False), (1000, True), (2000, True), (2001, False)])
def test_feed_size_boundaries(size, ok):
    summary, excluded = snap(stations=size - 10, excluded=10)
    if ok:
        check_snapshot(summary, excluded)
    else:
        with pytest.raises(ValueError, match="velib: feed_size"):
            check_snapshot(summary, excluded)


@pytest.mark.parametrize("excluded,ok", [(300, True), (310, False)])
def test_excluded_share_boundaries(excluded, ok):
    summary, _ = snap(stations=1000 - excluded)
    if ok:
        check_snapshot(summary, excluded)
    else:
        with pytest.raises(ValueError, match="excluded_share"):
            check_snapshot(summary, excluded)


@pytest.mark.parametrize("bikes,ok", [(4999, False), (5000, True), (30000, True), (30001, False)])
def test_bikes_boundaries(bikes, ok):
    summary, excluded = snap(bikes=bikes, ebike=bikes // 3)
    if ok:
        check_snapshot(summary, excluded)
    else:
        with pytest.raises(ValueError, match="velib: bikes"):
            check_snapshot(summary, excluded)


@pytest.mark.parametrize("ebike,ok", [(900, False), (1000, True), (7000, True), (7100, False)])
def test_ebike_share_boundaries(ebike, ok):
    summary, excluded = snap(bikes=10000, ebike=ebike)
    if ok:
        check_snapshot(summary, excluded)
    else:
        with pytest.raises(ValueError, match="ebike_share"):
            check_snapshot(summary, excluded)


def test_zero_bikes_fails_on_total_not_division():
    summary, excluded = snap(bikes=0, ebike=0)
    with pytest.raises(ValueError, match="velib: bikes"):
        check_snapshot(summary, excluded)


def test_previous_day_record_cases():
    assert previous_day_record([], "2026-12-19") is None
    assert previous_day_record([DAY2], "2026-12-19") is None
    assert previous_day_record([{**DAY1, "date": "2026-12-17"}], "2026-12-19") is None
    assert previous_day_record([DAY1, DAY2], "2026-12-19") == DAY1


def test_previous_day_record_crosses_month_boundary():
    last = {**DAY1, "date": "2026-12-31"}
    assert previous_day_record([last], "2027-01-01") == last


def change(**kw):
    return {**DAY1, **kw}


def test_no_previous_passes():
    check_against_previous(DAY2, None)


@pytest.mark.parametrize("stations,ok", [(1114, True), (1113, False)])
def test_station_change_boundaries(stations, ok):
    if ok:
        check_against_previous(change(stations=stations), DAY1)
    else:
        with pytest.raises(ValueError, match="stations change"):
            check_against_previous(change(stations=stations), DAY1)


@pytest.mark.parametrize("excluded,ok", [(283, True), (284, False)])
def test_excluded_change_boundaries(excluded, ok):
    if ok:
        check_against_previous(change(excluded_stations=excluded), DAY1)
    else:
        with pytest.raises(ValueError, match="excluded_change"):
            check_against_previous(change(excluded_stations=excluded), DAY1)


@pytest.mark.parametrize("bikes,ok", [(22808, True), (22809, False)])
def test_bikes_change_boundaries(bikes, ok):
    if ok:
        check_against_previous(change(bikes=bikes), DAY1)
    else:
        with pytest.raises(ValueError, match="bikes change"):
            check_against_previous(change(bikes=bikes), DAY1)


def test_zero_previous_skips_ratio_checks():
    check_against_previous(DAY2, change(stations=0, bikes=0))
