from pathlib import Path

from dashboard.config import load_cities

CONFIG = Path(__file__).resolve().parent.parent / "config"


def test_load_cities_five():
    cities = load_cities(CONFIG / "cities.json")
    assert [c["id"] for c in cities] == ["paris", "lyon", "marseille", "seoul", "busan"]
