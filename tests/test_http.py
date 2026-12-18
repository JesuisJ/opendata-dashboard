"""Tests for fetch/http.py. Fake opener and sleep: no real network, no real waiting."""

import http.client as http_client
import io
import urllib.error

import pytest

from dashboard.fetch import http

URL = "https://example.test/v1/data?lat=1&lon=2"


class FakeResponse:
    def __init__(self, status=200, body=b'{"ok": true}', headers=None):
        self.status = status
        self.headers = headers or {}
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def http_error(code, headers=None):
    return urllib.error.HTTPError(URL, code, "err", headers or {}, io.BytesIO(b"{}"))


class FakeOpener:
    """Returns or raises the queued items in order; records each request."""

    def __init__(self, *items):
        self.items = list(items)
        self.requests = []

    def __call__(self, request, timeout=None):
        self.requests.append(request)
        item = self.items.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def run(opener, **kwargs):
    sleeps = []
    result = http.get_json(URL, opener=opener, sleep=sleeps.append, **kwargs)
    return result, sleeps


def test_parse_retry_after():
    assert http.parse_retry_after("5") == 5.0
    assert http.parse_retry_after(None) is None
    assert http.parse_retry_after("Wed, 21 Oct 2026 07:28:00 GMT") is None


def test_compute_wait_backoff_and_cap():
    assert [http.compute_wait(a, None) for a in (1, 2, 3)] == [2.0, 4.0, 8.0]
    assert http.compute_wait(1, 7.0) == 7.0
    assert http.compute_wait(1, 600.0) == 60.0


def test_success_first_try():
    opener = FakeOpener(FakeResponse())
    result, sleeps = run(opener)
    assert result == {"ok": True}
    assert sleeps == []
    assert opener.requests[0].get_header("User-agent") == "opendata-dashboard/0.1"


def test_429_follows_retry_after():
    opener = FakeOpener(http_error(429, {"Retry-After": "7"}), FakeResponse())
    result, sleeps = run(opener)
    assert result == {"ok": True}
    assert sleeps == [7.0]


def test_retry_after_capped_at_60():
    opener = FakeOpener(http_error(429, {"Retry-After": "600"}), FakeResponse())
    _, sleeps = run(opener)
    assert sleeps == [60.0]


def test_5xx_retried_then_succeeds():
    opener = FakeOpener(http_error(503), http_error(500), FakeResponse())
    result, sleeps = run(opener)
    assert result == {"ok": True}
    assert sleeps == [2.0, 4.0]


def test_connection_error_retried():
    opener = FakeOpener(urllib.error.URLError("down"), FakeResponse())
    result, sleeps = run(opener)
    assert result == {"ok": True}
    assert sleeps == [2.0]


def test_fails_after_three_attempts():
    opener = FakeOpener(http_error(500), http_error(500), http_error(500))
    sleeps = []
    with pytest.raises(RuntimeError, match="3 attempts"):
        http.get_json(URL, opener=opener, sleep=sleeps.append)
    assert len(opener.requests) == 3
    assert sleeps == [2.0, 4.0]


def test_404_fails_immediately():
    opener = FakeOpener(http_error(404), FakeResponse())
    sleeps = []
    with pytest.raises(RuntimeError, match="404"):
        http.get_json(URL, opener=opener, sleep=sleeps.append)
    assert len(opener.requests) == 1
    assert sleeps == []


def test_request_has_no_api_key():
    opener = FakeOpener(FakeResponse())
    run(opener)
    sent = opener.requests[0]
    assert sent.full_url == URL
    assert "key" not in sent.full_url.lower()
    assert "authorization" not in {k.lower() for k in sent.headers}


def test_error_message_names_the_failed_url():
    opener = FakeOpener(http_error(429), http_error(429), http_error(429))
    with pytest.raises(RuntimeError, match="429") as info:
        http.get_json(URL, opener=opener, sleep=lambda _s: None)
    assert URL in str(info.value)
    opener = FakeOpener(http_error(404))
    with pytest.raises(RuntimeError) as info:
        http.get_json(URL, opener=opener, sleep=lambda _s: None)
    assert URL in str(info.value)


def test_retry_is_logged_to_stderr(capsys):
    opener = FakeOpener(http_error(429, {"Retry-After": "7"}), FakeResponse())
    run(opener)
    err = capsys.readouterr().err
    assert "retry 1/2" in err
    assert "status=429" in err
    assert "wait=7.0s" in err


def test_no_stderr_output_on_first_try_success(capsys):
    run(FakeOpener(FakeResponse()))
    assert capsys.readouterr().err == ""


def test_connection_error_reason_is_logged(capsys):
    opener = FakeOpener(urllib.error.URLError("connection reset"), FakeResponse())
    run(opener)
    err = capsys.readouterr().err
    assert "status=0" in err
    assert "reason=URLError:" in err
    assert "connection reset" in err


def test_incomplete_read_is_retried(capsys):
    opener = FakeOpener(http_client.IncompleteRead(b"ab"), FakeResponse())
    result, sleeps = run(opener)
    assert result == {"ok": True}
    assert sleeps == [2.0]
    assert "IncompleteRead" in capsys.readouterr().err
