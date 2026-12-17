import hmac
from contextlib import asynccontextmanager
from pathlib import Path

from aiogram.types import MenuButtonWebApp, Update, WebAppInfo
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.bot.instance import dp, get_bot
from app.core.config import settings
from app.api.deps import current_user
from app.api.v1.finance import router as finance_router
from app.models import User


@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.bot_token and settings.webhook_base_url and settings.webhook_secret:
        bot = get_bot()
        await bot.set_webhook(
            f"{settings.webhook_base_url.rstrip('/')}/tg/webhook/{settings.webhook_secret}",
            secret_token=settings.webhook_secret,
            allowed_updates=["message", "callback_query"],
        )
        if settings.app_url:
            await bot.set_chat_menu_button(
                menu_button=MenuButtonWebApp(text="Intizomly", web_app=WebAppInfo(url=settings.app_url))
            )
    yield


app = FastAPI(title="INTIZOMLY", version="0.1.0", lifespan=lifespan)


@app.get("/api/v1/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/tg/webhook/{secret}")
async def webhook(
    secret: str,
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
) -> dict[str, bool]:
    expected = settings.webhook_secret
    if not expected or not hmac.compare_digest(secret, expected) or not hmac.compare_digest(
        x_telegram_bot_api_secret_token or "", expected
    ):
        raise HTTPException(403)
    bot = get_bot()
    update = Update.model_validate(await request.json(), context={"bot": bot})
    await dp.feed_update(bot, update)
    return {"ok": True}


app.include_router(finance_router, prefix="/api/v1")


@app.get("/api/v1/me")
async def me(user: User = Depends(current_user)) -> dict:
    return {"id": user.telegram_id, "first_name": user.first_name, "language": user.language, "timezone": user.timezone}


static_dir = Path(__file__).resolve().parent.parent / "static"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="web")
