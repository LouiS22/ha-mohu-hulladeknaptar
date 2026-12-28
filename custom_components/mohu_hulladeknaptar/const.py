"""Állandók és feliratok."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "mohu_hulladeknaptar"

CONF_SOURCE: Final = "source"
CONF_DISTRICT: Final = "district"
CONF_STREET: Final = "street"
CONF_HOUSE: Final = "house_number"
CONF_VERIFY_SSL: Final = "verify_ssl"
CONF_LANGUAGE: Final = "language"
CONF_TYPES: Final = "types"
CONF_EXCLUDED: Final = "excluded_types"
CONF_REMINDER_START: Final = "reminder_start"
CONF_REMINDER_END: Final = "reminder_end"

DEFAULT_LANGUAGE: Final = "hu"
DEFAULT_REMINDER_START: Final = "18:00:00"
DEFAULT_REMINDER_END: Final = "08:00:00"
LANGUAGES: Final = ["hu", "en"]

UPDATE_INTERVAL: Final = timedelta(hours=12)
RETRY_INTERVAL: Final = timedelta(hours=1)
STALE_AFTER: Final = timedelta(days=3)
KEEP_PAST: Final = timedelta(days=62)

COMMUNAL: Final = "communal"
SELECTIVE: Final = "selective"
GREEN: Final = "green"
BIO: Final = "bio"
OTHER: Final = "other"
# A megjelenítés sorrendje is ez.
WASTE_TYPES: Final = [COMMUNAL, SELECTIVE, GREEN, BIO, OTHER]

TYPE_ICONS: Final = {
    COMMUNAL: "mdi:trash-can",
    SELECTIVE: "mdi:recycle",
    GREEN: "mdi:leaf",
    BIO: "mdi:food-apple",
    OTHER: "mdi:dump-truck",
}

TEXTS: Final[dict[str, dict[str, str]]] = {
    "hu": {
        COMMUNAL: "Kommunális hulladék",
        SELECTIVE: "Szelektív hulladék",
        GREEN: "Kerti zöldhulladék",
        BIO: "Konyhai zöld- és élelmiszerhulladék",
        OTHER: "Egyéb hulladék",
        "next": "Következő szállítás",
        "calendar": "Hulladéknaptár",
        "due": "Ki kell tenni",
        "out": "Kitéve",
        "last_success": "Utolsó sikeres frissítés",
    },
    "en": {
        COMMUNAL: "Mixed waste",
        SELECTIVE: "Recycling",
        GREEN: "Garden waste",
        BIO: "Kitchen and food waste",
        OTHER: "Other waste",
        "next": "Next collection",
        "calendar": "Waste calendar",
        "due": "Bins due out",
        "out": "Put out",
        "last_success": "Last successful update",
    },
}


def text(language: str, key: str) -> str:
    """A kulcshoz tartozó felirat a választott nyelven."""
    return TEXTS.get(language, TEXTS[DEFAULT_LANGUAGE])[key]


def translation_key(language: str, key: str) -> str:
    """A felületi szöveg kulcsa a választott nyelven.

    A Home Assistant a saját nyelve szerint választ fordítási fájlt, itt viszont a magyar
    az alapértelmezett, és az angol külön választható. Ezért mindkét fájl mindkét nyelvet
    tartalmazza, az angol szövegek kulcsa ``_en`` végződésű.
    """
    return key if language == DEFAULT_LANGUAGE else f"{key}_{language}"
