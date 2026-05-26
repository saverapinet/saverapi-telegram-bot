"""Oddiy va tezkor JSON-asosli i18n. babel kerakmas.

Foydalanish:
    from bot.utils.i18n import i18n
    text = i18n.t("uz", "start.greeting", name="Ali")
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from loguru import logger


SUPPORTED = ("uz", "ru", "en")
LANG_NAMES = {"uz": "O'zbekcha", "ru": "Русский", "en": "English"}
LANG_FLAGS = {"uz": "🇺🇿", "ru": "🇷🇺", "en": "🇬🇧"}


class I18n:
    def __init__(self, locales_dir: Path, default: str = "uz") -> None:
        self.locales_dir = locales_dir
        self.default = default
        self._data: dict[str, dict[str, Any]] = {}
        self._load()

    def _load(self) -> None:
        for code in SUPPORTED:
            path = self.locales_dir / code / "messages.json"
            if path.exists():
                with path.open(encoding="utf-8") as f:
                    self._data[code] = json.load(f)
                logger.info("Loaded locale: {} ({} keys)", code, _count_keys(self._data[code]))
            else:
                self._data[code] = {}
                logger.warning("Locale file missing: {}", path)

    def _lookup(self, lang: str, dotted_key: str) -> str | None:
        parts = dotted_key.split(".")
        node: Any = self._data.get(lang)
        for p in parts:
            if not isinstance(node, dict) or p not in node:
                return None
            node = node[p]
        return node if isinstance(node, str) else None

    def t(self, lang: str | None, key: str, /, **kwargs: Any) -> str:
        lang = lang if lang in SUPPORTED else self.default
        text = self._lookup(lang, key)
        if text is None and lang != self.default:
            text = self._lookup(self.default, key)
        if text is None:
            return key
        try:
            return text.format(**kwargs) if kwargs else text
        except Exception:  # noqa: BLE001
            return text

    def reload(self) -> None:
        self._data.clear()
        self._load()


def _count_keys(d: dict[str, Any]) -> int:
    n = 0
    for v in d.values():
        if isinstance(v, dict):
            n += _count_keys(v)
        else:
            n += 1
    return n


from bot.config import BASE_DIR, settings  # noqa: E402


i18n = I18n(BASE_DIR / "bot" / "locales", default=settings.default_language)
