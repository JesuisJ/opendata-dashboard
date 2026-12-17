"""DEMO weather rows (fixed seed, used only for --demo builds)."""

from dashboard.demo.seed import rng_for


def make_demo_weather_row(city_id: str, day: str) -> dict:
    rng = rng_for("weather", city_id, day)
    temp_max = round(rng.uniform(2.0, 18.0), 1)
    return {
        "date": day,
        "temp_max_c": temp_max,
        "temp_min_c": round(temp_max - rng.uniform(3.0, 8.0), 1),
        "precip_mm": round(rng.uniform(0.0, 8.0), 1),
        "pm25_mean": round(rng.uniform(4.0, 30.0), 1),
        "eaqi_max": rng.randint(10, 100),
    }


def make_demo_weather_rows(city_id: str, dates: list[str]) -> list[dict]:
    return [make_demo_weather_row(city_id, day) for day in dates]
