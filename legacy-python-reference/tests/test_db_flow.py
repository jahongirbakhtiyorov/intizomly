import hashlib
import hmac
import json
import time
from datetime import datetime
from types import SimpleNamespace
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

import httpx
import pytest

import app.db.session as session_mod
from app.bot.handlers.basic import text_message
from app.core.config import settings
from app.main import app

TOKEN = "123456:TEST"


def init_data(uid: int, name: str = "Ali") -> str:
    data = {"auth_date": str(int(time.time())), "user": json.dumps({"id": uid, "first_name": name})}
    check = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
    data["hash"] = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    return urlencode(data)


def client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t")


def auth(uid=1):
    return {"Authorization": f"tma {init_data(uid)}"}


class FakeMessage:
    def __init__(self, text, uid=1, mid=1):
        self.text = text
        self.from_user = SimpleNamespace(id=uid, first_name="Ali", username=None)
        self.chat = SimpleNamespace(id=uid)
        self.message_id = mid
        self.replies = []

    async def answer(self, text, reply_markup=None):
        self.replies.append((text, reply_markup))


async def test_api_requires_auth(db):
    async with client() as c:
        assert (await c.get("/api/v1/finance/month")).status_code == 401
        assert (await c.get("/api/v1/finance/month", headers={"Authorization": "tma garbage"})).status_code == 401


async def test_bot_message_is_saved_and_visible_in_api_after_restart(db):
    m = FakeMessage("Bugun 35 ming so'm ovqatga ishlatdim.")
    await text_message(m)
    assert "35 000 UZS xarajat saqlandi" in m.replies[0][0] and m.replies[0][1] is not None

    session_mod._maker = None  # simulate a server restart / redeploy: only the database remains
    async with client() as c:
        r = await c.get("/api/v1/finance/month", headers=auth())
        body = r.json()
    assert body["expense"] == 35000 and body["income"] == 0
    assert body["transactions"][0]["category"] == "food" and body["transactions"][0]["source"] == "bot"


async def test_duplicate_telegram_delivery_saves_once(db):
    await text_message(FakeMessage("15 ming transportga ketdi", mid=7))
    again = FakeMessage("15 ming transportga ketdi", mid=7)
    await text_message(again)
    assert again.replies == []  # silent on retry
    async with client() as c:
        assert (await c.get("/api/v1/finance/month", headers=auth())).json()["expense"] == 15000


async def test_debt_message_not_saved(db):
    m = FakeMessage("Do'stimga 100 ming so'm qarz berdim")
    await text_message(m)
    assert "saqlanmadi" in m.replies[0][0]
    async with client() as c:
        assert (await c.get("/api/v1/finance/month", headers=auth())).json()["expense"] == 0


async def test_non_finance_message_honest(db):
    m = FakeMessage("2 ta tuxum yedim")
    await text_message(m)
    assert "Hech narsa saqlanmadi" in m.replies[0][0]


async def test_manual_add_delete_and_user_isolation(db):
    async with client() as c:
        r = await c.post("/api/v1/finance/transactions", headers=auth(1),
                         json={"kind": "income", "amount": "200000", "description": "stipendiya"})
        assert r.status_code == 201
        tx_id = r.json()["id"]
        r = await c.post("/api/v1/finance/transactions", headers=auth(1), json={"kind": "expense", "amount": "-5"})
        assert r.status_code == 422
        assert (await c.delete(f"/api/v1/finance/transactions/{tx_id}", headers=auth(2))).status_code == 404  # other user
        assert (await c.get("/api/v1/finance/month", headers=auth(1))).json()["income"] == 200000
        assert (await c.delete(f"/api/v1/finance/transactions/{tx_id}", headers=auth(1))).status_code == 204
        assert (await c.get("/api/v1/finance/month", headers=auth(1))).json()["income"] == 0


async def test_allowed_ids_blocks_others(db, monkeypatch):
    monkeypatch.setattr(settings, "allowed_telegram_ids", "1")
    async with client() as c:
        assert (await c.get("/api/v1/finance/month", headers=auth(1))).status_code == 200
        assert (await c.get("/api/v1/finance/month", headers=auth(2))).status_code == 403
