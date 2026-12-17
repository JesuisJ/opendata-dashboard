import pytest

from dashboard.sources import supply_bike_rows, supply_transport_rows

LINES = [{"id": "metro-1", "mode": "metro", "code": "1"}]
STATIONS = [{"id": "demo-a", "capacity": 35}]
DATES = ["2026-12-15", "2026-12-16"]


def test_demo_mode_flag_true():
    rows, demo = supply_transport_rows("demo", LINES, DATES)
    assert demo is True and len(rows) == 2
    rows, demo = supply_bike_rows("demo", STATIONS, DATES)
    assert demo is True and len(rows) == 2


def test_live_mode_not_implemented():
    with pytest.raises(NotImplementedError):
        supply_transport_rows("live", LINES, DATES)
    with pytest.raises(NotImplementedError):
        supply_bike_rows("live", STATIONS, DATES)
