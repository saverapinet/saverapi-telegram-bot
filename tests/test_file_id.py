"""file_id yo'li: SDK qatlami, kesh va xizmat xabarlari filtri (tarmoqsiz)."""
import asyncio
import json
from types import SimpleNamespace

import pytest
from aiogram.exceptions import TelegramBadRequest
from saverapi import NotFoundError

from bot.handlers import youtube as yt
from bot.middlewares.service_media import is_service_media
from bot.services.saverapi import SaverAPI, api_root, normalize_bot_username


class FakeClient:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []

    async def youtube_telegram(self, url, fmt, bot_username):
        self.calls.append((url, fmt, bot_username))
        nxt = self.responses.pop(0)
        if isinstance(nxt, Exception):
            raise nxt
        return nxt

    async def youtube(self, url, fmt):
        self.calls.append(("youtube", url, fmt))
        return {"url": "https://cdn/x.mp4"}


class FakeRedis:
    def __init__(self):
        self.data = {}

    async def get(self, key):
        return self.data.get(key)

    async def set(self, key, value, ex=None):
        self.data[key] = value

    async def delete(self, key):
        self.data.pop(key, None)


class FakeMessage:
    def __init__(self, reject=0):
        self.sent = []
        self.reject = reject

    async def _send(self, kind, file_id, **kw):
        if self.reject:
            self.reject -= 1
            raise TelegramBadRequest(method=None, message="wrong file identifier")
        self.sent.append((kind, file_id))

    async def answer_video(self, video, **kw):
        await self._send("video", video, **kw)

    async def answer_audio(self, audio, **kw):
        await self._send("audio", audio, **kw)


def run(coro):
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def fast_sleep(monkeypatch):
    async def no_sleep(_):
        return None

    monkeypatch.setattr(asyncio, "sleep", no_sleep)


def test_api_root_and_username():
    assert api_root("https://saverapi.net") == "https://saverapi.net/api"
    assert api_root("https://saverapi.net/api/") == "https://saverapi.net/api"
    assert normalize_bot_username("mybot") == "@mybot"
    assert normalize_bot_username("@MyBot") == "@MyBot"
    assert normalize_bot_username("") == ""


def test_file_id_returned_after_processing():
    client = FakeClient(
        {"status": "processing", "retry_after": 3},
        {"status": "success", "file_id": "BAAC", "media_type": "video"},
    )
    data = run(SaverAPI(client=client).youtube_file_id("https://youtu.be/a", "720", "mybot"))
    assert data["file_id"] == "BAAC"
    assert client.calls == [("https://youtu.be/a", "720", "@mybot")] * 2


def test_file_id_falls_back_to_none():
    api_error = FakeClient(NotFoundError(404, "API endpoint not found"))
    assert run(SaverAPI(client=api_error).youtube_file_id("u", "720", "@b")) is None

    no_id = FakeClient({"status": "error"})
    assert run(SaverAPI(client=no_id).youtube_file_id("u", "720", "@b")) is None

    # Still processing when the wait budget runs out.
    slow = FakeClient({"status": "processing", "retry_after": 30})
    assert run(SaverAPI(client=slow).youtube_file_id("u", "720", "@b", max_wait=10)) is None
    assert len(slow.calls) == 1

    # No bot username or an unsupported format: the API is not called at all.
    unused = FakeClient()
    assert run(SaverAPI(client=unused).youtube_file_id("u", "720", "")) is None
    assert run(SaverAPI(client=unused).youtube_file_id("u", "2160", "@b")) is None
    assert unused.calls == []


def test_handler_sends_file_id_and_caches_it():
    client = FakeClient({"status": "success", "file_id": "BAAC", "media_type": "video", "title": "T", "author": "A", "size": 5})
    redis, msg = FakeRedis(), FakeMessage()
    sent = run(yt._try_file_id(msg, SaverAPI(client=client), redis, "https://youtu.be/vid", "vid", "720", "en"))
    assert sent["file_id"] == "BAAC" and msg.sent == [("video", "BAAC")]
    assert json.loads(redis.data["yt:file_id:mybot:vid:720"])["file_id"] == "BAAC"

    # Second request for the same video: served from the cache, no API call.
    msg2 = FakeMessage()
    assert run(yt._try_file_id(msg2, SaverAPI(client=FakeClient()), redis, "https://youtu.be/vid", "vid", "720", "en"))
    assert msg2.sent == [("video", "BAAC")]


def test_handler_audio_and_stale_cache():
    redis = FakeRedis()
    redis.data["yt:file_id:mybot:vid:mp3"] = json.dumps({"file_id": "OLD", "media_type": "audio"})
    client = FakeClient({"status": "success", "file_id": "NEW", "media_type": "audio"})
    msg = FakeMessage(reject=1)  # Telegram rejects the cached id once
    sent = run(yt._try_file_id(msg, SaverAPI(client=client), redis, "https://youtu.be/vid", "vid", "mp3", "en"))
    assert sent["file_id"] == "NEW" and msg.sent == [("audio", "NEW")]
    assert json.loads(redis.data["yt:file_id:mybot:vid:mp3"])["file_id"] == "NEW"


def test_handler_returns_none_so_caller_falls_back(monkeypatch):
    redis, msg = FakeRedis(), FakeMessage()
    failing = FakeClient(NotFoundError(404, "gone"))
    assert run(yt._try_file_id(msg, SaverAPI(client=failing), redis, "u", "vid", "720", "en")) is None
    assert msg.sent == [] and redis.data == {}

    monkeypatch.setattr(yt.settings, "youtube_file_id", False)
    untouched = FakeClient()
    assert run(yt._try_file_id(msg, SaverAPI(client=untouched), redis, "u", "vid", "720", "en")) is None
    assert untouched.calls == []


def test_service_media_filter():
    user = SimpleNamespace(id=5)
    admin = SimpleNamespace(id=1)

    def m(**kw):
        base = dict(text=None, video=None, audio=None, document=None, animation=None, from_user=user)
        base.update(kw)
        return SimpleNamespace(**base)

    assert is_service_media(m(video=object()), [1])
    assert is_service_media(m(audio=object()), [1])
    assert not is_service_media(m(video=object(), from_user=admin), [1])  # admin broadcast media
    assert not is_service_media(m(text="https://youtu.be/x"), [1])
    assert not is_service_media(m(), [1])
    assert not is_service_media(None, [1])
