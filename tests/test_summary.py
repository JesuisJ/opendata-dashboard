import pytest

from dashboard.transform.summary import count_bands, eaqi_band, summarize_city


@pytest.mark.parametrize(
    ("value", "band"),
    [
        (0, "good"),
        (20, "good"),
        (21, "fair"),
        (40, "fair"),
        (41, "moderate"),
        (60, "moderate"),
        (61, "poor"),
        (80, "poor"),
        (81, "very_poor"),
        (100, "very_poor"),
        (101, "extremely_poor"),
        (250, "extremely_poor"),
        (None, None),
    ],
)
def test_eaqi_band_edges(value, band):
    assert eaqi_band(value) == band


def test_count_bands_all_keys_and_skips_none():
    counts = count_bands([10, 20, 21, None, 100, 101])
    assert counts == {
        "good": 2,
        "fair": 1,
        "moderate": 0,
        "poor": 0,
        "very_poor": 1,
        "extremely_poor": 1,
    }
    assert list(count_bands([]).values()) == [0] * 6


def test_summarize_city_all_null_gives_none():
    series = {k: [None, None] for k in ("temp_max_c", "temp_min_c", "precip_mm")}
    series.update({"pm25_mean": [None], "eaqi_max": [None]})
    s = summarize_city(series)
    assert all(v is None for v in s.values())


def test_summarize_city_values():
    series = {
        "temp_max_c": [10, 11],
        "temp_min_c": [1, 2],
        "precip_mm": [0.5, 0.25],
        "pm25_mean": [10.0, 12.0],
        "eaqi_max": [30, 70],
    }
    s = summarize_city(series)
    assert s["temp_max_mean_c"] == 10.5 and s["precip_total_mm"] == 0.8
    assert s["pm25_mean"] == 11.0 and s["eaqi_max"] == 70
