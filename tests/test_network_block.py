import socket
import urllib.request
from pathlib import Path

import pytest

from dashboard import pipeline
from dashboard.fetch.http import get_json

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_urlopen_is_blocked():
    with pytest.raises(RuntimeError, match="Network access is blocked"):
        urllib.request.urlopen("https://example.com")


@pytest.fixture
def no_sockets(monkeypatch):
    def _fail(*args, **kwargs):
        raise AssertionError("A real socket was opened")

    monkeypatch.setattr(socket, "socket", _fail)
    monkeypatch.setattr(socket, "create_connection", _fail)


def test_get_json_without_opener_is_blocked(no_sockets):
    with pytest.raises(RuntimeError, match="Network access is blocked"):
        get_json("https://example.invalid/x")


def test_pipeline_main_without_get_json_is_blocked(no_sockets, tmp_path, capsys):
    argv = [
        "--config",
        str(REPO_ROOT / "config"),
        "--out",
        str(tmp_path / "out"),
        "--raw-dir",
        str(tmp_path / "raw"),
    ]
    code = pipeline.main(argv, sleep=lambda seconds: None)
    assert code == 1
    assert "Network access is blocked" in capsys.readouterr().err
