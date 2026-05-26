"""Yordamchi formatlash funksiyalari."""
from __future__ import annotations

import html
import re


URL_RE = re.compile(
    r"https?://[^\s\)\]\}>\"']+",
    re.IGNORECASE,
)


def extract_url(text: str | None) -> str | None:
    if not text:
        return None
    m = URL_RE.search(text)
    return m.group(0).rstrip(".,!?;:") if m else None


def human_size(size: int | None) -> str:
    if not size:
        return "—"
    units = ["B", "KB", "MB", "GB", "TB"]
    s = float(size)
    for u in units:
        if s < 1024:
            return f"{s:.1f} {u}"
        s /= 1024
    return f"{s:.1f} PB"


def safe_html(text: str | None) -> str:
    if not text:
        return ""
    return html.escape(text, quote=False)


def truncate(text: str, n: int = 200) -> str:
    if len(text) <= n:
        return text
    return text[: n - 1] + "…"
