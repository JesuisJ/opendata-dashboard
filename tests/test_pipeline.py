import json
import shutil
from datetime import UTC, date, datetime
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

from dashboard.pipeline import main, process_city, run, throttled
from dashboard.store.history_file import write_month_files
from dashboard.transform import bikes_checks

FIX = Path(__file__).resolve().parent / "fixtures" / "open_meteo"
NOW = datetime(2026, 12, 18, 5, 17, tzinfo=UTC)

CONFIG = Path(__file__).resolve().parent.parent / "config"


REAL_LIMITS = dict(bikes_checks.SNAPSHOT_LIMITS)
TINY_FEED_LIMITS = {
    "feed_size": (1, 100),
    "excluded_share": (0.0, 0.9),
    "bikes": (1, 100),
    "ebike_share": (0.0, 1.0),
}


@pytest.fixture(autouse=True)
def tiny_feed_limits(monkeypatch):
    """The recorded fixture has only 7 stations, so use fixture-sized limits by default."""
    monkeypatch.setattr(bikes_checks, "SNAPSHOT_LIMITS", TINY_FEED_LIMITS)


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


VELIB = Path(__file__).resolve().parent / "fixtures" / "velib"


def _fixture(kind, city):
    return json.loads((FIX / f"{kind}_{city}.json").read_text(encoding="utf-8"))


COUNTS = Path(__file__).resolve().parent / "fixtures" / "paris_counts" / "raw.json"


def _counts_page(url):
    """Serve the recorded rows 100 at a time, like the API's offset/limit."""
    offset = int(parse_qs(urlparse(url).query)["offset"][0])
    return {"results": _load(COUNTS)["results"][offset : offset + 100]}


def fake_get_json(calls=None, fail_on=None):
    """Serve recorded fixtures: Seoul for Asia/Seoul URLs, Paris otherwise."""

    def get(url):
        if calls is not None:
            calls.append(url)
        if fail_on is not None and len(calls) == fail_on:
            raise RuntimeError("HTTP 500 (simulated)")
        if "opendata.paris.fr" in url:
            return _counts_page(url)
        if "smovengo" in url:
            name = url.rsplit("/", 1)[-1]
            return json.loads((VELIB / name).read_text(encoding="utf-8"))
        kind = "air" if "air-quality" in url else "weather"
        return _fixture(kind, "seoul" if "Asia" in url else "paris")

    return get


def _run_live(out, calls=None, **kw):
    kw.setdefault("sleep", lambda s: None)
    return run(CONFIG, out, fake_get_json(calls), NOW, demo=False, **kw)


def test_live_run_weather_and_bikes_real_transport_demo(tmp_path):
    data = _load(_run_live(tmp_path))
    assert data["sections"]["weather"]["demo"] is False
    assert data["sections"]["transport"]["demo"] is True
    bikes = data["sections"]["bikes"]
    assert bikes["demo"] is False and bikes["source"] == "gbfs-velib"
    assert bikes["summary"]["stations"] == 4 and bikes["excluded_stations"] == 3
    assert bikes["as_of"] == "2026-12-18T05:20:00Z"
    assert (tmp_path / "data" / "dashboard.json").exists()
    assert not (tmp_path / "data" / "demo").exists()


def test_live_run_has_30_complete_days_per_city(tmp_path):
    data = _load(_run_live(tmp_path))
    cities = data["sections"]["weather"]["cities"]
    assert [c["id"] for c in cities] == ["paris", "lyon", "marseille", "seoul", "busan"]
    for city in cities:
        assert len(city["dates"]) == 30
        assert city["dates"][0] == "2026-11-18" and city["dates"][-1] == "2026-12-17"
        assert all(len(v) == 30 for v in city["series"].values())
        assert None not in city["series"]["temp_max_c"]
    assert data["generated_at"] == "2026-12-18T05:17:00Z"


def test_live_run_makes_twelve_requests_with_pauses(tmp_path):
    calls, naps = [], []
    _run_live(tmp_path, calls, sleep=naps.append)
    assert len(calls) == 15  # 10 weather/air + 2 Velib + 3 Paris counts pages
    assert naps == [1.0] * 14


def test_throttled_skips_wait_before_first_request():
    naps = []
    get = throttled(lambda url: url, naps.append)
    assert [get("a"), get("b"), get("c")] == ["a", "b", "c"]
    assert naps == [1.0, 1.0]


def test_failed_request_exits_one_and_writes_nothing(tmp_path):
    calls = []
    with pytest.raises(RuntimeError):
        run(CONFIG, tmp_path, fake_get_json(calls, fail_on=4), NOW, sleep=lambda s: None)
    assert not list(tmp_path.iterdir())
    code = main(
        ["--out", str(tmp_path), "--config", str(CONFIG), "--raw-dir", str(tmp_path / "raw")],
        get_json=fake_get_json([], fail_on=4),
        now_utc=NOW,
        sleep=lambda s: None,
    )
    assert code == 1
    assert not (tmp_path / "data").exists()


def test_invalid_payload_writes_nothing(tmp_path):
    def bad(url):
        payload = fake_get_json()(url)
        key = "hourly" if "air-quality" in url else "daily"
        payload[key + "_units"] = {}
        return payload

    with pytest.raises(ValueError):
        run(CONFIG, tmp_path, bad, NOW, sleep=lambda s: None)
    assert not list(tmp_path.iterdir())


def test_transport_live_mode_exits_one_with_message(tmp_path, capsys):
    cfg = tmp_path / "config"
    shutil.copytree(CONFIG, cfg)
    sources = {"weather": "live", "transport": "live", "bikes": "live", "mobility": "live"}
    (cfg / "sources.json").write_text(json.dumps(sources), encoding="utf-8")
    out = tmp_path / "out"
    code = main(
        ["--out", str(out), "--config", str(cfg), "--raw-dir", str(tmp_path / "raw")],
        get_json=fake_get_json([]),
        now_utc=NOW,
        sleep=lambda s: None,
    )
    assert code == 1
    assert "transport stays DEMO" in capsys.readouterr().err
    assert not out.exists()


def test_use_cache_reads_saved_raw_without_requests(tmp_path):
    raw = tmp_path / "raw"
    first = _load(_run_live(tmp_path / "a", raw_dir=raw))
    assert (raw / "velib-station-status" / "paris.json").exists()
    assert (raw / "open-meteo-weather" / "paris.json").exists()
    assert (raw / "open-meteo-air-quality" / "seoul.json").exists()

    def forbidden(url):
        raise AssertionError("no request expected with --use-cache")

    out = run(CONFIG, tmp_path / "b", forbidden, NOW, raw_dir=raw, use_cache=True)
    assert _load(out) == first


def test_use_cache_missing_raw_fails_without_output(tmp_path):
    code = main(
        ["--use-cache", "--out", str(tmp_path / "o"), "--raw-dir", str(tmp_path / "none")]
        + ["--config", str(CONFIG)],
        now_utc=NOW,
    )
    assert code == 1
    assert not (tmp_path / "o").exists()


def test_process_city_seoul_and_paris_fixtures():
    cities = {c["id"]: c for c in json.loads((CONFIG / "cities.json").read_text("utf-8"))}
    for cid, fx in (("paris", "paris"), ("seoul", "seoul")):
        raw = {"weather": _fixture("weather", fx), "air": _fixture("air", fx)}
        view = process_city(cities[cid], raw, date(2026, 12, 18), 30)
        assert view["id"] == cid and len(view["dates"]) == 30
        assert None not in view["series"]["pm25_mean"]
        assert view["summary"]["eaqi_max"] == max(view["series"]["eaqi_max"])


def test_process_city_excludes_incomplete_today():
    cities = {c["id"]: c for c in json.loads((CONFIG / "cities.json").read_text("utf-8"))}
    raw = {"weather": _fixture("weather", "paris"), "air": _fixture("air", "paris")}
    view = process_city(cities["paris"], raw, date(2026, 12, 18), 30)
    assert "2026-12-18" not in view["dates"]
    short = process_city(cities["paris"], raw, date(2026, 12, 17), 30)
    assert short["dates"][-1] == "2026-12-16" and "2026-12-17" not in short["dates"]


def test_main_demo_exit_zero(tmp_path):
    assert main(["--demo", "--out", str(tmp_path), "--config", str(CONFIG)]) == 0
    assert (tmp_path / "data" / "demo" / "dashboard.json").exists()


def test_main_network_failure_exits_one(tmp_path, capsys):
    def offline(url):
        raise RuntimeError("Request failed after 3 attempts (last status 0)")

    args = ["--out", str(tmp_path / "o"), "--config", str(CONFIG), "--raw-dir", str(tmp_path / "r")]
    assert main(args, get_json=offline, now_utc=NOW, sleep=lambda s: None) == 1
    assert "error:" in capsys.readouterr().err
    assert not (tmp_path / "o").exists()


def test_demo_bikes_mode_in_live_run_stays_demo(tmp_path):
    cfg = tmp_path / "config"
    shutil.copytree(CONFIG, cfg)
    sources = {"weather": "live", "transport": "demo", "bikes": "demo", "mobility": "live"}
    (cfg / "sources.json").write_text(json.dumps(sources), encoding="utf-8")
    calls = []
    out = run(cfg, tmp_path / "o", fake_get_json(calls), NOW, sleep=lambda s: None)
    assert _load(out)["sections"]["bikes"]["demo"] is True
    assert len(calls) == 13


def test_velib_429_stops_without_output(tmp_path):
    def get(url):
        if "opendata.paris.fr" in url:
            return _counts_page(url)
        if "smovengo" in url:
            raise RuntimeError("Request failed after 3 attempts (last status 429)")
        return fake_get_json()(url)

    with pytest.raises(RuntimeError):
        run(CONFIG, tmp_path, get, NOW, sleep=lambda s: None)
    assert not list(tmp_path.iterdir())


def _history_run(tmp_path, **kw):
    (tmp_path / "hin").mkdir(exist_ok=True)
    return _run_live(tmp_path / "out", history=(tmp_path / "hin", tmp_path / "hout"), **kw)


def test_history_run_adds_section_and_files(tmp_path):
    data = _load(_history_run(tmp_path))
    section = data["sections"]["bikes_history"]
    assert data["schema_version"] == 5
    assert section["demo"] is False and section["source"] == "gbfs-velib-history"
    assert section["days"] == 1 and section["records"][0]["date"] == "2026-12-18"
    assert (tmp_path / "hout/velib/2026-12.jsonl").exists()


def test_history_run_with_use_cache(tmp_path):
    raw = tmp_path / "raw"
    _history_run(tmp_path, raw_dir=raw)
    (tmp_path / "hout2").mkdir()
    out = run(
        CONFIG,
        tmp_path / "out2",
        None,
        NOW,
        raw_dir=raw,
        use_cache=True,
        history=(tmp_path / "hin", tmp_path / "hout2"),
    )
    assert _load(out)["sections"]["bikes_history"]["days"] == 1


def test_no_history_args_no_section(tmp_path):
    assert "bikes_history" not in _load(_run_live(tmp_path))["sections"]


def test_history_not_written_for_demo_bikes(tmp_path):
    config = tmp_path / "config"
    shutil.copytree(CONFIG, config)
    sources = _load(config / "sources.json")
    sources["bikes"] = "demo"
    (config / "sources.json").write_text(json.dumps(sources), encoding="utf-8")
    (tmp_path / "hin").mkdir()
    out = run(
        config, tmp_path / "out", fake_get_json(), NOW, sleep=lambda s: None,
        history=(tmp_path / "hin", tmp_path / "hout"),
    )  # fmt: skip
    assert "bikes_history" not in _load(out)["sections"]
    assert not (tmp_path / "hout").exists()


def test_demo_run_never_writes_history(tmp_path):
    (tmp_path / "hin").mkdir()
    code = main(
        ["--demo", "--out", str(tmp_path / "o"), "--history-in", str(tmp_path / "hin"),
         "--history-out", str(tmp_path / "hout")]
    )  # fmt: skip
    assert code == 0 and not (tmp_path / "hout").exists()


def test_only_one_history_arg_is_error(tmp_path):
    with pytest.raises(SystemExit) as exc:
        main(["--out", str(tmp_path), "--history-in", str(tmp_path)])
    assert exc.value.code == 2


def test_missing_history_dir_exits_one_without_output(tmp_path, capsys):
    code = main(
        ["--out", str(tmp_path / "o"), "--history-in", str(tmp_path / "nope"),
         "--history-out", str(tmp_path / "hout")],
        get_json=fake_get_json(), now_utc=NOW, sleep=lambda s: None,
    )  # fmt: skip
    assert code == 1 and not (tmp_path / "o" / "data" / "dashboard.json").exists()


def test_live_run_mobility_section_from_fixture(tmp_path):
    section = _load(_run_live(tmp_path))["sections"]["mobility"]
    assert section["demo"] is False and section["source"] == "paris-multimodal-counts"
    assert section["license"] == "ODbL" and section["provider"] == "Ville de Paris"
    assert section["dates"][0] == "2026-11-18" and section["dates"][-1] == "2026-12-17"
    assert len(section["series"]["bikes"]) == 30
    assert section["series"]["bikes"][-1] == 275786  # real 2026-12-17 total in the fixture
    assert section["series"]["bikes"][section["dates"].index("2026-12-11")] is None


def test_mobility_failure_stops_without_output(tmp_path):
    def get(url):
        if "opendata.paris.fr" in url:
            raise RuntimeError("Request failed after 3 attempts (last status 500)")
        return fake_get_json()(url)

    with pytest.raises(RuntimeError):
        run(CONFIG, tmp_path, get, NOW, sleep=lambda s: None)
    assert not list(tmp_path.iterdir())


def test_mobility_use_cache_matches_live(tmp_path):
    raw = tmp_path / "raw"
    first = _load(_run_live(tmp_path / "a", raw_dir=raw))["sections"]["mobility"]
    assert (raw / "paris-multimodal-counts" / "paris.json").exists()
    out = run(CONFIG, tmp_path / "b", None, NOW, raw_dir=raw, use_cache=True)
    assert _load(out)["sections"]["mobility"] == first


def test_real_limits_reject_small_fixture_feed(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(bikes_checks, "SNAPSHOT_LIMITS", REAL_LIMITS)
    out = tmp_path / "o"
    hout = tmp_path / "hout"
    (tmp_path / "hin").mkdir()
    code = main(
        ["--out", str(out), "--history-in", str(tmp_path / "hin"), "--history-out", str(hout)],
        get_json=fake_get_json(), now_utc=NOW, sleep=lambda s: None,
    )  # fmt: skip
    assert code == 1 and "velib:" in capsys.readouterr().err
    assert not (out / "data" / "dashboard.json").exists() and not hout.exists()


def test_history_doubling_vs_yesterday_fails_without_output(tmp_path):
    hin = tmp_path / "hin"
    write_month_files(hin, [_yesterday_record(bikes=5)])
    hout = tmp_path / "hout"
    with pytest.raises(ValueError, match="velib: bikes change"):
        _run_live(tmp_path / "out", history=(hin, hout))
    assert not hout.exists() and not (tmp_path / "out" / "data" / "dashboard.json").exists()


def _yesterday_record(bikes):
    return {
        "date": "2026-12-17", "as_of": "2026-12-17T05:20:00Z", "stations": 4, "bikes": bikes,
        "mechanical": bikes - 1, "ebike": 1, "docks": 5, "empty_stations": 0,
        "full_stations": 0, "partial_stations": 4, "excluded_stations": 3,
    }  # fmt: skip


def test_demo_run_passes_with_real_limits(tmp_path, monkeypatch):
    monkeypatch.setattr(bikes_checks, "SNAPSHOT_LIMITS", REAL_LIMITS)
    assert main(["--demo", "--out", str(tmp_path / "o")]) == 0
