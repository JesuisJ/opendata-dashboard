import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
I18N_DIR = ROOT / "site" / "i18n"
INDEX_HTML = ROOT / "site" / "index.html"
LANGS = ("en", "fr", "ko")
PLACEHOLDER = re.compile(r"\{\w+\}")


def load(lang):
    return json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))


def base_keys(lang):
    return {key for key in load(lang) if not key.endswith(".one")}


def test_all_languages_have_the_same_base_keys():
    en_keys = base_keys("en")
    for lang in ("fr", "ko"):
        assert base_keys(lang) == en_keys, lang


def test_one_keys_have_a_base_key_with_the_same_placeholders():
    for lang in LANGS:
        data = load(lang)
        for key in (k for k in data if k.endswith(".one")):
            base = key.removesuffix(".one")
            assert base in data, (lang, key)
            assert set(PLACEHOLDER.findall(data[key])) == set(PLACEHOLDER.findall(data[base])), (
                lang,
                key,
            )


def test_no_empty_values():
    for lang in LANGS:
        for key, value in load(lang).items():
            assert isinstance(value, str), (lang, key)
            assert value.strip(), (lang, key)


def test_placeholders_match_english_for_every_key():
    en = load("en")
    for lang in ("fr", "ko"):
        data = load(lang)
        for key, en_value in en.items():
            if key not in data:  # optional ".one" plural keys
                assert key.endswith(".one"), (lang, key)
                continue
            assert set(PLACEHOLDER.findall(data[key])) == set(PLACEHOLDER.findall(en_value)), (
                lang,
                key,
            )


def test_sources_placeholder_in_banner_in_all_languages():
    for lang in LANGS:
        assert "{sources}" in load(lang)["demo.banner.partial"], lang


def test_demo_badge_and_watermark_are_demo_everywhere():
    for lang in LANGS:
        data = load(lang)
        assert data["demo.badge"] == "DEMO", lang
        assert data["demo.watermark"] == "DEMO", lang


def test_index_html_data_i18n_keys_exist_in_english():
    html = INDEX_HTML.read_text(encoding="utf-8")
    keys = set(re.findall(r'data-i18n(?:-aria-label)?="([^"]+)"', html))
    assert keys, "index.html has no data-i18n keys to check"
    en = load("en")
    missing = keys - set(en)
    assert not missing, sorted(missing)
