from aiogram import BaseMiddleware

from app.core.config import settings


class OwnerOnly(BaseMiddleware):
    """Personal-use guard: ignore everyone not listed in ALLOWED_TELEGRAM_IDS (when set)."""

    async def __call__(self, handler, event, data):
        allowed = settings.allowed_ids
        user = getattr(event, "from_user", None)
        if allowed and (user is None or user.id not in allowed):
            return None
        return await handler(event, data)
