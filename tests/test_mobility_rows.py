from datetime import date, timedelta

import pytest

from dashboard.demo.bikes import make_demo_station_rows
from dashboard.demo.transport import make_demo_transport_rows
from dashboard.transform.mobility_rows import validate_station_rows, validate_transport_rows

DATES = [(date(2026, 12, 1) + timedelta(days=i)).isoformat() for i in range(14)]
LINES = [{"id": "metro-1", "mode": "metro", "code": "1"}]
STATIONS = [{"id": "demo-a", "capacity": 35}]


def t(**kw):
    row = {"line_id": "metro-1", "date": "2026-12-01", "disruptions": 1}
    return {**row, **kw}


def b(**kw):
    row = {"id": "demo-a", "name": "A", "capacity": 35, "mechanical": 5, "ebike": 2, "docks": 28}
    return {**row, **kw}


@pytest.mark.parametrize("bad", [-1, 1.5, "3", None, True])
def test_transport_bad_values(bad):
    with pytest.raises(ValueError):
        validate_transport_rows([t(disruptions=bad)], {"metro-1"})


def test_transport_unknown_line_and_duplicate():
    with pytest.raises(ValueError):
        validate_transport_rows([t(line_id="x")], {"metro-1"})
    with pytest.raises(ValueError):
        validate_transport_rows([t(), t()], {"metro-1"})


def test_stations_bad_rows():
    for bad in (
        b(mechanical=-1),
        b(ebike=1.5),
        b(mechanical="3"),
        b(docks=None),
        b(capacity=0),
        b(name=""),
        {k: v for k, v in b().items() if k != "docks"},
    ):
        with pytest.raises(ValueError):
            validate_station_rows([bad])
    with pytest.raises(ValueError):
        validate_station_rows([b(), b()])


def test_demo_output_passes_contract():
    validate_transport_rows(make_demo_transport_rows(LINES, DATES), {"metro-1"})
    validate_station_rows(make_demo_station_rows(STATIONS, "2026-12-01"))
