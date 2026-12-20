from datetime import date
from urllib.parse import parse_qs, urlparse

import pytest

from dashboard.fetch.paris_counts import PAGE_SIZE, build_url, fetch_paris_counts


def test_url_asks_for_server_side_daily_sum_in_paris_time():
    url = build_url(date(2026, 11, 11), date(2026, 12, 18), 100)
    q = {k: v[0] for k, v in parse_qs(urlparse(url).query).items()}
    assert urlparse(url).netloc == "opendata.paris.fr"
    assert "comptage-multimodal-comptages" in url
    assert q["timezone"] == "Europe/Paris"
    assert "sum(nb_usagers)" in q["select"] and "date_format(t,'yyyy-MM-dd')" in q["group_by"]
    assert q["where"] == "t >= date'2026-11-11' and t < date'2026-12-18'"
    assert q["limit"] == "100" and q["offset"] == "100"


def _pager(total):
    rows = [{"day": "2026-12-01", "mode": "Vélos", "total": i} for i in range(total)]
    calls = []

    def get(url):
        calls.append(url)
        offset = int(parse_qs(urlparse(url).query)["offset"][0])
        return {"total_count": PAGE_SIZE, "results": rows[offset : offset + PAGE_SIZE]}

    return get, calls


def test_reads_pages_until_a_short_page_ignoring_total_count():
    get, calls = _pager(203)
    assert len(fetch_paris_counts(get, date(2026, 11, 11), date(2026, 12, 18))["results"]) == 203
    assert len(calls) == 3


def test_exact_multiple_of_page_size_needs_one_more_call():
    get, calls = _pager(200)
    assert len(fetch_paris_counts(get, date(2026, 11, 11), date(2026, 12, 18))["results"]) == 200
    assert len(calls) == 3


def test_runaway_paging_raises():
    get, _ = _pager(10_000)
    with pytest.raises(ValueError):
        fetch_paris_counts(get, date(2026, 11, 11), date(2026, 12, 18))


@pytest.mark.parametrize("bad", [[], {"total_count": 1}, {"results": "x"}])
def test_bad_envelope_raises(bad):
    with pytest.raises(ValueError):
        fetch_paris_counts(lambda url: bad, date(2026, 11, 11), date(2026, 12, 18))
