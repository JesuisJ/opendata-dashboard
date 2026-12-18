import json
from pathlib import Path

import pytest

from dashboard.fetch.velib import INFORMATION_URL, STATUS_URL, fetch_velib

FIX = Path(__file__).resolve().parent / "fixtures" / "velib"
BAD_ENVELOPES = [
    [],
    {"data": {"stations": []}},
    {"lastUpdatedOther": 1, "data": {}},
    {"lastUpdatedOther": "1", "data": {"stations": []}},
]


def _load(name):
    return json.loads((FIX / f"{name}.json").read_text(encoding="utf-8"))


def fake_get(calls):
    def get(url):
        calls.append(url)
        return _load("station_information" if url == INFORMATION_URL else "station_status")

    return get


def test_fetch_makes_exactly_two_requests_to_the_velib_host():
    calls = []
    raw = fetch_velib(fake_get(calls))
    assert calls == [INFORMATION_URL, STATUS_URL]
    assert all("velib-metropole-opendata.smovengo.cloud" in u for u in calls)
    assert set(raw) == {"information", "status"}


@pytest.mark.parametrize("bad", BAD_ENVELOPES)
def test_bad_envelope_raises(bad):
    with pytest.raises(ValueError):
        fetch_velib(lambda url: bad)


def test_request_error_is_not_swallowed():
    def boom(url):
        raise RuntimeError("HTTP 429 (simulated)")

    with pytest.raises(RuntimeError):
        fetch_velib(boom)
