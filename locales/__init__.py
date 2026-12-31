"""Translate application messages only. Data and internal identifiers stay unchanged."""
import json
from pathlib import Path

ENGLISH = json.loads(Path(__file__).with_name("en.json").read_text(encoding="utf-8"))


def translate(message, language):
    return ENGLISH.get(message, message) if language == "en" else message
