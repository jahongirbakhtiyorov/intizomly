from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from app.bot.handlers.basic import router
from app.bot.middleware import OwnerOnly
from app.core.config import settings

dp = Dispatcher()
dp.message.outer_middleware(OwnerOnly())
dp.callback_query.outer_middleware(OwnerOnly())
dp.include_router(router)

_bot: Bot | None = None


def get_bot() -> Bot:
    global _bot
    if _bot is None:
        _bot = Bot(settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    return _bot
