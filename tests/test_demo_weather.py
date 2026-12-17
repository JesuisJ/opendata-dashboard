from dashboard.demo.weather import make_demo_weather_rows

DATES = ["2026-12-14", "2026-12-15", "2026-12-16"]


def test_same_input_same_output():
    assert make_demo_weather_rows("paris", DATES) == make_demo_weather_rows("paris", DATES)


def test_row_shape_and_cities_differ():
    rows = make_demo_weather_rows("paris", DATES)
    assert [r["date"] for r in rows] == DATES
    assert set(rows[0]) == {
        "date",
        "temp_max_c",
        "temp_min_c",
        "precip_mm",
        "pm25_mean",
        "eaqi_max",
    }
    assert rows != make_demo_weather_rows("seoul", DATES)
