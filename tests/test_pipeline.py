import json
from pathlib import Path

import pytest

from dashboard.pipeline import main, run

CONFIG = Path(__file__).resolve().parent.parent / "config"


def _load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_demo_run_all_sections_demo(tmp_path):
    data = _load(run(CONFIG, tmp_path, None, None, demo=True))
    assert data["window_days"] == 30
    assert all(sec["demo"] is True for sec in data["sections"].values())
    assert len(data["sections"]["weather"]["cities"]) == 5


def test_demo_run_twice_same_bytes(tmp_path):
    a = run(CONFIG, tmp_path / "a", None, None, demo=True).read_bytes()
    b = run(CONFIG, tmp_path / "b", None, None, demo=True).read_bytes()
    assert a == b


def test_live_run_not_implemented(tmp_path):
    with pytest.raises(NotImplementedError, match="개발 예정"):
        run(CONFIG, tmp_path, None, None, demo=False)
    assert not list(tmp_path.iterdir())


def test_main_demo_exit_zero(tmp_path):
    assert main(["--demo", "--out", str(tmp_path), "--config", str(CONFIG)]) == 0
    assert (tmp_path / "data" / "demo" / "dashboard.json").exists()


def test_main_live_exit_one_with_message(tmp_path, capsys):
    code = main(["--out", str(tmp_path), "--config", str(CONFIG)])
    assert code == 1
    assert "개발 예정" in capsys.readouterr().err
    assert not list(tmp_path.iterdir())
