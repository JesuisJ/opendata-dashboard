import json

from dashboard.render.write_json import write_json


def test_roundtrip_and_no_temp_left(tmp_path):
    target = tmp_path / "a" / "d.json"
    data = {"k": [1, None, "한"]}
    write_json(target, data)
    assert json.loads(target.read_text(encoding="utf-8")) == data
    assert [p.name for p in target.parent.iterdir()] == ["d.json"]
