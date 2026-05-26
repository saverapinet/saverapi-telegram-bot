"""URL bo'yicha hosting nomini aniqlash."""
from __future__ import annotations

import re
from urllib.parse import urlparse


HOSTINGS: dict[str, list[str]] = {
    "youtube": ["youtube.com", "youtu.be", "music.youtube.com", "m.youtube.com"],
    "instagram": ["instagram.com", "instagr.am"],
    "tiktok": ["tiktok.com", "vt.tiktok.com", "vm.tiktok.com"],
    "twitter": ["twitter.com", "x.com", "t.co", "mobile.twitter.com"],
    "facebook": ["facebook.com", "fb.watch", "fb.com", "m.facebook.com"],
    "pinterest": ["pinterest.com", "pin.it"],
    "likee": ["likee.video", "l.likee.video", "likee.com"],
    "reddit": ["reddit.com", "redd.it", "v.redd.it"],
    "threads": ["threads.net"],
    "snapchat": ["snapchat.com"],
    "vk": ["vk.com", "vkvideo.ru"],
    "soundcloud": ["soundcloud.com"],
    "dailymotion": ["dailymotion.com", "dai.ly"],
    "twitch": ["twitch.tv", "clips.twitch.tv"],
    "linkedin": ["linkedin.com"],
    "tumblr": ["tumblr.com"],
    "ok": ["ok.ru", "odnoklassniki.ru"],
    "bilibili": ["bilibili.com", "b23.tv"],
    "9gag": ["9gag.com"],
    "kuaishou": ["kuaishou.com"],
    "rumble": ["rumble.com"],
    "vimeo": ["vimeo.com"],
}


def _normalise(host: str) -> str:
    host = host.lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def detect_hosting(url: str) -> str | None:
    try:
        parsed = urlparse(url)
    except Exception:
        return None
    if not parsed.netloc:
        return None
    host = _normalise(parsed.netloc)
    for name, domains in HOSTINGS.items():
        for d in domains:
            if host == d or host.endswith("." + d):
                return name
    return None


_URL_RE = re.compile(r"https?://\S+", re.IGNORECASE)


def find_first_url(text: str | None) -> str | None:
    if not text:
        return None
    m = _URL_RE.search(text)
    return m.group(0).rstrip(".,!?;:") if m else None
