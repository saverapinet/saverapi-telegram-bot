from __future__ import annotations

from aiogram.filters import BaseFilter
from aiogram.types import Message

from bot.services.url_detector import detect_hosting, find_first_url


class UrlFilter(BaseFilter):
    """Xabar matnida bizga kerakli hosting'lardan birining URL'i bormi tekshiradi.

    Topilsa kwargs sifatida `url` va `hosting` ni handler'ga uzatadi.

    `only` — faqat shu hosting'lardan birini qabul qilish (masalan ("youtube",)).
    `exclude` — shu hosting'larni rad etish (downloader uchun ("youtube",)).
    """

    def __init__(
        self,
        only: tuple[str, ...] | None = None,
        exclude: tuple[str, ...] | None = None,
    ) -> None:
        self.only = only
        self.exclude = exclude

    async def __call__(self, message: Message) -> bool | dict:
        text = message.text or message.caption
        url = find_first_url(text)
        if not url:
            return False
        hosting = detect_hosting(url)
        if not hosting:
            return False
        if self.only and hosting not in self.only:
            return False
        if self.exclude and hosting in self.exclude:
            return False
        return {"url": url, "hosting": hosting}
