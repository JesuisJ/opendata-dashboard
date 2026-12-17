"""Shared test fixtures. Tests must never touch the real network."""

import urllib.request

import pytest


@pytest.fixture(autouse=True)
def block_network(monkeypatch):
    """Make urllib.request.urlopen fail so no test calls a real API."""

    def _blocked(*args, **kwargs):
        raise RuntimeError("Network access is blocked in tests")

    monkeypatch.setattr(urllib.request, "urlopen", _blocked)
