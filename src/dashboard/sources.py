"""Pick the row supplier for each source mode."""

from dashboard.demo.bikes import make_demo_bike_rows
from dashboard.demo.transport import make_demo_transport_rows

NOT_READY = "live mode is under development (개발 예정)"


def supply_transport_rows(
    mode: str, lines: list[dict], dates: list[str]
) -> tuple[list[dict], bool]:
    if mode == "demo":
        return make_demo_transport_rows(lines, dates), True
    raise NotImplementedError(f"transport: {NOT_READY}")


def supply_bike_rows(mode: str, stations: list[dict], dates: list[str]) -> tuple[list[dict], bool]:
    if mode == "demo":
        return make_demo_bike_rows(stations, dates), True
    raise NotImplementedError(f"bikes: {NOT_READY}")
