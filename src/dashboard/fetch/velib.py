"""Vélib' GBFS requests: station information and station status (no key, no state)."""

BASE_URL = "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole"
INFORMATION_URL = f"{BASE_URL}/station_information.json"
STATUS_URL = f"{BASE_URL}/station_status.json"


def _check_feed(payload, label: str) -> dict:
    """Raise ValueError when the GBFS envelope is not as expected; return the payload."""
    if not isinstance(payload, dict):
        raise ValueError(f"{label}: response is not an object")
    if isinstance(payload.get("lastUpdatedOther"), bool) or not isinstance(
        payload.get("lastUpdatedOther"), int
    ):
        raise ValueError(f"{label}: 'lastUpdatedOther' must be an integer (Unix seconds)")
    data = payload.get("data")
    if not isinstance(data, dict) or not isinstance(data.get("stations"), list):
        raise ValueError(f"{label}: response has no 'data.stations' list")
    return payload


def fetch_information(get_json) -> dict:
    return _check_feed(get_json(INFORMATION_URL), "velib station_information")


def fetch_status(get_json) -> dict:
    return _check_feed(get_json(STATUS_URL), "velib station_status")


def fetch_velib(get_json) -> dict:
    """Two requests. Returns {"information": payload, "status": payload}."""
    return {"information": fetch_information(get_json), "status": fetch_status(get_json)}
