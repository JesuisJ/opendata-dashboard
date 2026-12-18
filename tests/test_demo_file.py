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
    assert data["schema_version"] == 2
    sections = data["sections"]
    assert set(sections) == {"weather", "transport", "bikes"}
    assert all(sec["demo"] is True for sec in sections.values())
    for name in ("transport", "bikes"):
        assert sections[name]["source"].startswith("demo-")
        assert len(sections[name]["dates"]) == 30
    for city in sections["weather"]["cities"]:
        assert all(len(v) == 30 for v in city["series"].values())


def test_committed_bikes_fill_rate_daily_shape():
    bikes = json.loads(COMMITTED.read_text(encoding="utf-8"))["sections"]["bikes"]
    daily = bikes["summary"]["fill_rate_daily"]
    assert set(daily) == {s["id"] for s in bikes["stations"]}
    assert len(daily) == 5
    for values in daily.values():
        assert len(values) == len(bikes["dates"])
        assert all(v is None or 0 <= v <= 1 for v in values)
