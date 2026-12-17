from fastapi import Depends, Header, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import verify_init_data
from app.db.session import get_session
from app.models import User
from app.services.users import get_or_create_user


async def current_user(
    authorization: str | None = Header(default=None), session: AsyncSession = Depends(get_session)
) -> User:
    """Every API call carries `Authorization: tma <initData>`; verified server-side each time."""
    if not authorization or not authorization.startswith("tma "):
        raise HTTPException(401, "missing initData")
    try:
        tg = verify_init_data(authorization[4:], settings.bot_token, settings.init_data_max_age_seconds)
    except (ValueError, KeyError):
        raise HTTPException(401, "invalid initData")
    if settings.allowed_ids and tg["id"] not in settings.allowed_ids:
        raise HTTPException(403, "not allowed")
    user = await get_or_create_user(session, tg["id"], tg.get("first_name", ""), tg.get("username"))
    await session.commit()
    return user
