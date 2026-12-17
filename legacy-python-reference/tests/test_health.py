import hashlib
import hmac
import json
import time
from urllib.parse import urlencode

import pytest
from fastapi.testclient import TestClient

from app.core.security import verify_init_data
from app.main import app

TOKEN = "123456:TEST"


def make_init_data(user: dict, token: str = TOKEN, age: int = 0) -> str:
    data = {"auth_date": str(int(time.time()) - age), "user": json.dumps(user)}
    check = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    data["hash"] = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    return urlencode(data)


def test_health():
    assert TestClient(app).get("/api/v1/health").json() == {"status": "ok"}


def test_init_data_ok():
    assert verify_init_data(make_init_data({"id": 1, "first_name": "A"}), TOKEN, 60)["id"] == 1


def test_init_data_wrong_token():
    with pytest.raises(ValueError):
        verify_init_data(make_init_data({"id": 1}, token="999:OTHER"), TOKEN, 60)


def test_init_data_expired():
    with pytest.raises(ValueError):
        verify_init_data(make_init_data({"id": 1}, age=1000), TOKEN, 60)


def test_webhook_rejects_without_secret():
    assert TestClient(app).post("/tg/webhook/x", json={}).status_code == 403
