from datetime import date, timedelta

import pytest

from dashboard.demo.bikes import make_demo_bike_rows
from dashboard.demo.transport import make_demo_transport_rows
from dashboard.transform.mobility_rows import validate_bike_rows, validate_transport_rows

DATES = [(date(2026, 12, 1) + timedelta(days=i)).isoformat() for i in range(14)]
LINES = [{"id": "metro-1", "mode": "metro", "code": "1"}]
STATIONS = [{"id": "demo-a", "capacity": 35}]


def t(**kw):
    row = {"line_id": "metro-1", "date": "2026-12-01", "disruptions": 1}
    return {**row, **kw}


def b(**kw):
    row = {"station_id": "demo-a", "date": "2026-12-01", "mechanical": 5, "ebike": 2}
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


def test_bikes_bad_rows():
    caps = {"demo-a": 35}
    for bad in (
        b(mechanical=-1),
        b(ebike=1.5),
        b(mechanical="3"),
        b(station_id="z"),
        b(mechanical=30, ebike=6),
    ):
        with pytest.raises(ValueError):
            validate_bike_rows([bad], caps)
    with pytest.raises(ValueError):
        validate_bike_rows([b(), b()], caps)


def test_demo_output_passes_contract():
    validate_transport_rows(make_demo_transport_rows(LINES, DATES), {"metro-1"})
    validate_bike_rows(make_demo_bike_rows(STATIONS, DATES), {"demo-a": 35})
