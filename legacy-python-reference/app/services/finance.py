import uuid
from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Transaction, User

CATEGORIES = ["food", "transport", "education", "shopping", "health", "entertainment", "family", "other"]


async def create_transaction(
    session: AsyncSession,
    user: User,
    *,
    kind: str,
    amount: Decimal,
    occurred_on: date,
    category: str | None = None,
    description: str = "",
    source: str = "manual",
    raw_text: str | None = None,
    source_ref: str | None = None,
) -> tuple[Transaction, bool]:
    """Returns (transaction, created). A repeated source_ref returns the existing row with created=False."""
    if source_ref:
        existing = (
            await session.execute(select(Transaction).where(Transaction.source_ref == source_ref))
        ).scalar_one_or_none()
        if existing:
            return existing, False
    tx = Transaction(
        user_id=user.id, kind=kind, amount=amount, category=category, description=description[:500],
        occurred_on=occurred_on, source=source, raw_text=raw_text, source_ref=source_ref,
    )
    session.add(tx)
    await session.flush()
    return tx, True


def month_bounds(year: int, month: int) -> tuple[date, date]:
    start = date(year, month, 1)
    end = date(year + (month == 12), 1 if month == 12 else month + 1, 1)
    return start, end


async def list_transactions(session: AsyncSession, user: User, year: int, month: int, limit: int = 300):
    start, end = month_bounds(year, month)
    q = (
        select(Transaction)
        .where(Transaction.user_id == user.id, Transaction.deleted_at.is_(None),
               Transaction.occurred_on >= start, Transaction.occurred_on < end)
        .order_by(Transaction.occurred_on.desc(), Transaction.created_at.desc())
        .limit(limit)
    )
    return list((await session.execute(q)).scalars())


async def month_totals(session: AsyncSession, user: User, year: int, month: int) -> dict[str, Decimal]:
    start, end = month_bounds(year, month)
    q = (
        select(Transaction.kind, func.coalesce(func.sum(Transaction.amount), 0))
        .where(Transaction.user_id == user.id, Transaction.deleted_at.is_(None),
               Transaction.occurred_on >= start, Transaction.occurred_on < end)
        .group_by(Transaction.kind)
    )
    totals = {"income": Decimal(0), "expense": Decimal(0)}
    for kind, total in (await session.execute(q)).all():
        totals[kind] = Decimal(total)
    return totals


async def soft_delete(session: AsyncSession, user: User, tx_id: uuid.UUID) -> bool:
    tx = (
        await session.execute(
            select(Transaction).where(Transaction.id == tx_id, Transaction.user_id == user.id,
                                      Transaction.deleted_at.is_(None))
        )
    ).scalar_one_or_none()
    if tx is None:
        return False
    tx.deleted_at = datetime.now(timezone.utc)
    return True
