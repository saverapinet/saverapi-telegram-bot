from aiogram import Router

from . import common, downloader, youtube, top, subscription
from .admin import router as admin_router


def get_router() -> Router:
    root = Router(name="root")
    root.include_router(subscription.router)
    root.include_router(common.router)
    root.include_router(admin_router)
    root.include_router(youtube.router)
    root.include_router(top.router)
    root.include_router(downloader.router)
    return root


__all__ = ["get_router"]
