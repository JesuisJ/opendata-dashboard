import json
from pathlib import Path

from dashboard.pipeline import run

ROOT = Path(__file__).resolve().parent.parent
COMMITTED = ROOT / "site" / "data" / "demo" / "dashboard.json"


def test_committed_file_matches_fresh_demo_output(tmp_path):
    fresh = run(ROOT / "config", tmp_path, None, None, demo=True)
    assert COMMITTED.read_bytes() == fresh.read_bytes()


def test_committed_file_schema_and_demo_flags():
    data = json.loads(COMMITTED.read_text(encoding="utf-8"))
    assert data["schema_version"] == 5
    sections = data["sections"]
    assert set(sections) == {"weather", "transport", "bikes", "bikes_history", "mobility"}
    assert all(sec["demo"] is True for sec in sections.values())
    assert sections["transport"]["source"].startswith("demo-")
    assert len(sections["transport"]["dates"]) == 30
    assert sections["bikes"]["source"] == "demo-bikes"
    for city in sections["weather"]["cities"]:
        assert all(len(v) == 30 for v in city["series"].values())


def test_committed_bikes_snapshot_shape():
    bikes = json.loads(COMMITTED.read_text(encoding="utf-8"))["sections"]["bikes"]
    assert bikes["snapshot"] == "current" and bikes["summary"]["stations"] == 5
    assert len(bikes["top_stations"]) == 5
    total = bikes["summary"]["mechanical"] + bikes["summary"]["ebike"]
    assert total == bikes["summary"]["bikes"]


def test_committed_bikes_history_is_demo_and_thirty_days():
    history = json.loads(COMMITTED.read_text(encoding="utf-8"))["sections"]["bikes_history"]
    assert history["demo"] is True and history["days"] == 30
    assert len(history["records"]) == 30
