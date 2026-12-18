from datetime import date

import pytest

from dashboard.history_flow import build_bikes_history
from dashboard.store.history_file import write_month_files
from test_history import SECTION
from test_history_file import rec

TODAY = date(2026, 12, 18)


def test_first_run_creates_first_line(tmp_path):
    (tmp_path / "in").mkdir()
    out = build_bikes_history(tmp_path / "in", tmp_path / "out", SECTION, TODAY)
    assert [r["date"] for r in out] == ["2026-12-18"]
    assert (tmp_path / "out/velib/2026-12.jsonl").exists()


def test_missing_input_directory_fails_and_writes_nothing(tmp_path):
    with pytest.raises(FileNotFoundError):
        build_bikes_history(tmp_path / "nope", tmp_path / "out", SECTION, TODAY)
    assert not (tmp_path / "out").exists()


def test_duplicate_in_stored_history_fails(tmp_path):
    (tmp_path / "in/velib").mkdir(parents=True)
    line = '{"date": "2026-12-17"}\n'
    (tmp_path / "in/velib/2026-12.jsonl").write_text(line, encoding="utf-8")
    with pytest.raises(ValueError):
        build_bikes_history(tmp_path / "in", tmp_path / "out", SECTION, TODAY)


def test_window_is_30_days_but_file_keeps_all(tmp_path):
    write_month_files(tmp_path / "in", [rec("2026-10-01"), rec("2026-12-10")])
    out = build_bikes_history(tmp_path / "in", tmp_path / "out", SECTION, TODAY)
    assert [r["date"] for r in out] == ["2026-12-10", "2026-12-18"]
    assert "2026-10-01" in (tmp_path / "out/velib/2026-10.jsonl").read_text(encoding="utf-8")


def test_same_input_twice_same_bytes(tmp_path):
    (tmp_path / "in").mkdir()
    for name in ("o1", "o2"):
        build_bikes_history(tmp_path / "in", tmp_path / name, SECTION, TODAY)
    name = "velib/2026-12.jsonl"
    assert (tmp_path / "o1" / name).read_bytes() == (tmp_path / "o2" / name).read_bytes()
