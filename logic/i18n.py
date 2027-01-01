import json
from pathlib import Path


LOCALES_DIR = Path(__file__).resolve().parent.parent / "locales"
AVAILABLE_LANGUAGES = {
    "en": "English",
    "pl": "Polski",
    "de": "Deutsch",
    "fr": "Français",
    "es": "Español",
    "ru": "Русский",
}
_current_language = "en"
_translations = {}


def _load_language(language):
    path = LOCALES_DIR / f"{language}.json"
    if not path.exists():
        path = LOCALES_DIR / "en.json"

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def set_language(language):
    global _current_language, _translations
    if language not in AVAILABLE_LANGUAGES:
        language = "en"
    _current_language = language
    _translations = _load_language(language)


def tr(key, **values):
    text = _translations.get(key)
    if text is None:
        english = _load_language("en")
        text = english.get(key, key)
    try:
        return text.format(**values)
    except KeyError:
        return text


set_language("en")
