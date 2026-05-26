from aiogram import Router

from . import panel, stats, users, channels, broadcast, settings as admin_settings


router = Router(name="admin")
router.include_router(panel.router)
router.include_router(stats.router)
router.include_router(users.router)
router.include_router(channels.router)
router.include_router(broadcast.router)
router.include_router(admin_settings.router)
