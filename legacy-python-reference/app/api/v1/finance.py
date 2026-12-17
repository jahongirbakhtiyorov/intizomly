import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import current_user
from app.core.config import settings
from app.db.session import get_session
from app.models import User
from app.services import finance as svc

router = APIRouter(prefix="/finance", tags=["finance"])


class TxOut(BaseModel):
    id: uuid.UUID
    kind: str
    amount: float
    currency: str
    category: str | None
    description: str
    occurred_on: date
    source: str


class MonthOut(BaseModel):
    month: str
    currency: str
    income: float
    expense: float
    difference: float
    transactions: list[TxOut]


class TxIn(BaseModel):
    kind: Literal["income", "expense"]
    amount: Decimal = Field(gt=0, le=Decimal("1000000000000"), decimal_places=2)
    category: Literal[tuple(svc.CATEGORIES)] | None = None  # type: ignore[valid-type]
    description: str = Field(default="", max_length=500)
    occurred_on: date | None = None


def _tashkent_today() -> date:
    return datetime.now(ZoneInfo(settings.default_timezone)).date()


@router.get("/month", response_model=MonthOut)
async def get_month(
    month: str | None = Query(default=None, pattern=r"^\d{4}-(0[1-9]|1[0-2])$"),
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_session),
):
    today = _tashkent_today()
    year, mon = (int(month[:4]), int(month[5:])) if month else (today.year, today.month)
    txs = await svc.list_transactions(session, user, year, mon)
    totals = await svc.month_totals(session, user, year, mon)
    return MonthOut(
        month=f"{year:04d}-{mon:02d}", currency=settings.default_currency,
        income=float(totals["income"]), expense=float(totals["expense"]),
        difference=float(totals["income"] - totals["expense"]),
        transactions=[TxOut(id=t.id, kind=t.kind, amount=float(t.amount), currency=t.currency, category=t.category,
                            description=t.description, occurred_on=t.occurred_on, source=t.source) for t in txs],
    )


@router.post("/transactions", response_model=TxOut, status_code=201)
async def add_transaction(body: TxIn, user: User = Depends(current_user), session: AsyncSession = Depends(get_session)):
    category = body.category if body.kind == "expense" else None
    tx, _ = await svc.create_transaction(
        session, user, kind=body.kind, amount=body.amount, category=category or ("other" if body.kind == "expense" else None),
        description=body.description, occurred_on=body.occurred_on or _tashkent_today(), source="manual",
    )
    await session.commit()
    return TxOut(id=tx.id, kind=tx.kind, amount=float(tx.amount), currency=tx.currency, category=tx.category,
                 description=tx.description, occurred_on=tx.occurred_on, source=tx.source)


@router.delete("/transactions/{tx_id}", status_code=204)
async def delete_transaction(tx_id: uuid.UUID, user: User = Depends(current_user), session: AsyncSession = Depends(get_session)):
    if not await svc.soft_delete(session, user, tx_id):
        raise HTTPException(404, "not found")
    await session.commit()
