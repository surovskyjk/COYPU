# Checks on the files that ship with the application
import json
import re
from pathlib import Path

import pytest

import app_version

ROOT = Path(__file__).resolve().parent.parent
LANGUAGES = {path.stem: json.loads(path.read_text(encoding="utf-8"))
             for path in (ROOT / "translations").glob("*.json")}


def test_all_three_languages_are_there():
    assert {"cz", "de", "en"} <= set(LANGUAGES)


@pytest.mark.parametrize("language", sorted(LANGUAGES))
def test_translation_is_complete(language):
    english, translated = LANGUAGES["en"], LANGUAGES[language]
    assert sorted(english.keys() - translated.keys()) == [], "texts missing in this language"
    assert sorted(translated.keys() - english.keys()) == [], "texts missing in English"
    assert [key for key, text in translated.items() if english[key] and not text] == [], "empty texts"


# A text with a different {placeholder} than the English one crashes when the program fills it in
@pytest.mark.parametrize("language", sorted(LANGUAGES))
def test_placeholders_match_english(language):
    def placeholders(text):
        return sorted(set(re.findall(r"{(\w*)[^{}]*}", text))) if isinstance(text, str) else []

    wrong = [key for key, text in LANGUAGES[language].items()
             if placeholders(text) != placeholders(LANGUAGES["en"].get(key))]
    assert wrong == []


# COYPU.spec splits the version into numbers for the Windows file properties
def test_version_is_three_numbers():
    assert re.fullmatch(r"\d+\.\d+\.\d+", app_version.__version__)
