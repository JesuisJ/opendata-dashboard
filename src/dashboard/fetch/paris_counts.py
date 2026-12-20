"""Paris multimodal counts: daily totals per mode, aggregated on the server (no key)."""

from datetime import date
from urllib.parse import quote, urlencode

DATASET = "comptage-multimodal-comptages"
BASE_URL = f"https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/{DATASET}/records"
PAGE_SIZE = 100  # API maximum per call
MAX_PAGES = 5  # 7 modes x 37 days = 259 rows = 3 pages; the cap stops a runaway loop
TIMEZONE = "Europe/Paris"


def build_url(start: date, end: date, offset: int = 0) -> str:
    """Daily sum of nb_usagers per Paris-local day and mode, for start <= day < end."""
    params = {
        "select": "day, mode, sum(nb_usagers) as total",
        "where": f"t >= date'{start.isoformat()}' and t < date'{end.isoformat()}'",
        "group_by": "date_format(t,'yyyy-MM-dd') as day, mode",
        "order_by": "day, mode",
        "limit": PAGE_SIZE,
        "offset": offset,
        "timezone": TIMEZONE,
    }
    return f"{BASE_URL}?{urlencode(params, quote_via=quote)}"


def _check_page(page, label: str) -> list:
    if not isinstance(page, dict) or not isinstance(page.get("results"), list):
        raise ValueError(f"{label}: response has no 'results' list")
    return page["results"]


def fetch_paris_counts(get_json, start: date, end: date) -> dict:
    """Read pages until a short page. Returns {"results": [rows]}.

    `total_count` is not trusted: for grouped queries it only echoes the page size.
    """
    rows: list = []
    for page_no in range(MAX_PAGES):
        page = _check_page(get_json(build_url(start, end, page_no * PAGE_SIZE)), "paris counts")
        rows.extend(page)
        if len(page) < PAGE_SIZE:
            return {"results": rows}
    raise ValueError(f"paris counts: more than {MAX_PAGES * PAGE_SIZE} rows (page limit)")
