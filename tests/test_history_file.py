import pytest

from dashboard.store.history_file import read_history, write_month_files


def rec(date, bikes=10):
    return {
        "date": date,
        "as_of": f"{date}T05:20:00Z",
        "stations": 4,
        "bikes": bikes,
        "mechanical": bikes - 1,
        "ebike": 1,
        "docks": 5,
        "empty_stations": 0,
        "full_stations": 0,
        "partial_stations": 4,
        "excluded_stations": 3,
    }


def test_missing_directory_fails(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_history(tmp_path / "nope")


def test_directory_without_velib_is_empty(tmp_path):
    assert read_history(tmp_path) == []


def test_month_boundary_makes_two_files(tmp_path):
    write_month_files(tmp_path, [rec("2027-01-01"), rec("2026-12-31")])
    names = sorted(p.name for p in (tmp_path / "velib").iterdir())
    assert names == ["2026-12.jsonl", "2027-01.jsonl"]
    assert [r["date"] for r in read_history(tmp_path)] == ["2026-12-31", "2027-01-01"]


def test_same_input_same_bytes(tmp_path):
    records = [rec("2026-12-18"), rec("2026-12-17")]
    write_month_files(tmp_path / "a", records)
    write_month_files(tmp_path / "b", list(reversed(records)))
    a = (tmp_path / "a/velib/2026-12.jsonl").read_bytes()
    assert a == (tmp_path / "b/velib/2026-12.jsonl").read_bytes()
    assert a.endswith(b"\n") and a.splitlines()[0].startswith(b'{"date": "2026-12-17"')


def test_bad_line_is_error(tmp_path):
    (tmp_path / "velib").mkdir()
    (tmp_path / "velib" / "2026-12.jsonl").write_text("not json\n", encoding="utf-8")
    with pytest.raises(ValueError):
        read_history(tmp_path)
