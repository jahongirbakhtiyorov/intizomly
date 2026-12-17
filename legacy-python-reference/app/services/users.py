from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User


async def get_or_create_user(
    session: AsyncSession, telegram_id: int, first_name: str = "", username: str | None = None, language: str | None = None
) -> User:
    user = (await session.execute(select(User).where(User.telegram_id == telegram_id))).scalar_one_or_none()
    if user is None:
        user = User(telegram_id=telegram_id, first_name=first_name or "", username=username)
        session.add(user)
        await session.flush()
    else:
        if first_name and user.first_name != first_name:
            user.first_name = first_name
        if username != user.username:
            user.username = username
    return user
