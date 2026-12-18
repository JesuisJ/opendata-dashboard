"""HTTP GET with retries. Knows nothing about any specific API."""

import http.client
import json
import sys
import time
import urllib.error
import urllib.request

USER_AGENT = "opendata-dashboard/0.1"
MAX_WAIT_SECONDS = 60.0
TIMEOUT_SECONDS = 30


def parse_retry_after(value: str | None) -> float | None:
    """Read a Retry-After header given in seconds. Anything else gives None."""
    if value is None:
        return None
    try:
        seconds = float(value.strip())
    except ValueError:
        return None
    return seconds if seconds >= 0 else None


def compute_wait(attempt: int, retry_after: float | None) -> float:
    """Seconds to wait after a failed attempt (1-based): Retry-After, else 2/4/8, max 60."""
    wait = retry_after if retry_after is not None else 2.0**attempt
    return min(wait, MAX_WAIT_SECONDS)


def request_once(url: str, opener) -> tuple[int, dict, bytes]:
    """Send one GET request and return (status, headers, body). HTTP errors are returned."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with opener(request, timeout=TIMEOUT_SECONDS) as response:
            return response.status, dict(response.headers), response.read()
    except urllib.error.HTTPError as error:
        return error.code, dict(error.headers), error.read()


def _is_retryable(status: int) -> bool:
    return status == 429 or status >= 500


def _header(headers: dict, name: str) -> str | None:
    for key, value in headers.items():
        if key.lower() == name.lower():
            return value
    return None


def _log_retry(
    attempt: int, max_attempts: int, status: int, wait: float, url: str, reason: str = ""
) -> None:
    """Print one retry line to stderr (status 0 = connection error, reason says why)."""
    suffix = f" reason={reason}" if reason else ""
    print(
        f"retry {attempt}/{max_attempts - 1} status={status} wait={wait}s url={url}{suffix}",
        file=sys.stderr,
    )


def _describe_error(error: Exception) -> str:
    """Short 'ClassName: message' text for a connection error, on one line."""
    text = f"{type(error).__name__}: {error}"
    return " ".join(text.split())[:200]


def get_json(url: str, *, opener=None, sleep=time.sleep, max_attempts: int = 3) -> dict:
    """GET a JSON object. Retry 429/5xx/connection errors; other 4xx fail at once."""
    if opener is None:
        opener = urllib.request.urlopen  # looked up at call time, so tests can block it
    reason = ""
    for attempt in range(1, max_attempts + 1):
        reason = ""
        try:
            status, headers, body = request_once(url, opener)
        except (OSError, http.client.HTTPException) as error:  # URLError, timeouts, cut replies
            status, headers, body = 0, {}, b""
            reason = _describe_error(error)
        if status == 200:
            return json.loads(body)
        if status != 0 and not _is_retryable(status):
            raise RuntimeError(f"HTTP {status} (not retried) for {url}")
        if attempt == max_attempts:
            break
        retry_after = parse_retry_after(_header(headers, "Retry-After"))
        wait = compute_wait(attempt, retry_after)
        _log_retry(attempt, max_attempts, status, wait, url, reason)
        sleep(wait)
    raise RuntimeError(
        f"Request failed after {max_attempts} attempts (last status {status}) for {url}"
    )
