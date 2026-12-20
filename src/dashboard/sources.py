"""Pick the row supplier for each source mode."""

from dashboard.demo.transport import make_demo_transport_rows

NOT_READY = "live mode is not available; transport stays DEMO (decision 017)"


def supply_transport_rows(
    mode: str, lines: list[dict], dates: list[str]
) -> tuple[list[dict], bool]:
    if mode == "demo":
        return make_demo_transport_rows(lines, dates), True
    raise NotImplementedError(f"transport: {NOT_READY}")
