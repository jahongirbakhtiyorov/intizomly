import uuid
from datetime import datetime
from zoneinfo import ZoneInfo

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo,
)

from app.core.config import settings
from app.db.session import get_sessionmaker
from app.nlu.finance_parser import CATEGORY_LABEL_UZ, parse_finance_message
from app.services.finance import create_transaction, soft_delete
from app.services.users import get_or_create_user

router = Router()
TZ = ZoneInfo(settings.default_timezone)


def fmt_amount(value) -> str:
    n = int(value) if value == int(value) else value
    return f"{n:,}".replace(",", " ")


def open_app_keyboard() -> InlineKeyboardMarkup | None:
    if not settings.app_url:
        return None
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="📱 Intizomly ni ochish", web_app=WebAppInfo(url=settings.app_url))]]
    )


@router.message(CommandStart())
async def start(message: Message) -> None:
    name = message.from_user.first_name if message.from_user else ""
    if settings.database_url and message.from_user:
        async with get_sessionmaker()() as session:
            await get_or_create_user(session, message.from_user.id, name, message.from_user.username)
            await session.commit()
    await message.answer(
        f"Salom, {name}! 👋\nIntizomly botiga xush kelibsiz.\n\n"
        "Xarajat yoki daromadni oddiy yozing, masalan: <i>35 ming ovqatga ishlatdim</i> — men saqlab qo'yaman.\n"
        "Ilovani ochish uchun pastdagi tugmani bosing.",
        reply_markup=open_app_keyboard(),
    )


@router.message(Command("app"))
async def app_cmd(message: Message) -> None:
    await message.answer("Ilovani ochish:", reply_markup=open_app_keyboard())


@router.callback_query(F.data.startswith("undo:"))
async def undo(cb: CallbackQuery) -> None:
    try:
        tx_id = uuid.UUID(cb.data.split(":", 1)[1])
    except ValueError:
        await cb.answer("Xato")
        return
    async with get_sessionmaker()() as session:
        user = await get_or_create_user(session, cb.from_user.id, cb.from_user.first_name, cb.from_user.username)
        ok = await soft_delete(session, user, tx_id)
        await session.commit()
    await cb.answer("Bekor qilindi ↩️" if ok else "Allaqachon bekor qilingan")
    if cb.message and cb.message.reply_markup:
        rows = [[b for b in row if b.callback_data != cb.data] for row in cb.message.reply_markup.inline_keyboard]
        rows = [r for r in rows if r]
        try:
            await cb.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=rows) if rows else None)
        except Exception:
            pass


@router.message(F.text)
async def text_message(message: Message) -> None:
    if not settings.database_url or not message.from_user:
        await message.answer("Ma'lumotlar bazasi hali ulanmagan, shuning uchun hech narsa saqlanmadi.")
        return
    today = datetime.now(TZ).date()
    parsed = parse_finance_message(message.text or "", today)

    saved = []
    async with get_sessionmaker()() as session:
        user = await get_or_create_user(session, message.from_user.id, message.from_user.first_name, message.from_user.username)
        for i, rec in enumerate(parsed.records):
            tx, created = await create_transaction(
                session, user, kind=rec.kind, amount=rec.amount, category=rec.category, description=rec.description,
                occurred_on=rec.occurred_on, source="bot", raw_text=message.text,
                source_ref=f"tg:{message.chat.id}:{message.message_id}:{i}",
            )
            if created:
                saved.append((tx, rec))
        await session.commit()

    if saved:
        lines, buttons = [], []
        for n, (tx, rec) in enumerate(saved, 1):
            day = "" if rec.occurred_on == today else f" ({rec.occurred_on.strftime('%d.%m.%Y')})"
            if rec.kind == "expense":
                lines.append(f"💸 {fmt_amount(rec.amount)} UZS xarajat saqlandi{day}.\nKategoriya: {CATEGORY_LABEL_UZ[rec.category or 'other']}.")
            else:
                lines.append(f"💰 {fmt_amount(rec.amount)} UZS daromad saqlandi{day}.")
            label = "↩️ Bekor qilish" if len(saved) == 1 else f"↩️ {n}-ni bekor qilish"
            buttons.append([InlineKeyboardButton(text=label, callback_data=f"undo:{tx.id}")])
        text = "\n\n".join(lines) + "\nMoliya bo'limi yangilandi."
        if parsed.unrecognized:
            text += "\n\nXabarning qolgan qismi saqlanmadi (bu bo'limlar hali ulanmagan)."
        if parsed.debt_detected:
            text += "\nQarz haqidagi qism ham saqlanmadi: Qarzlar bo'limi hali ulanmagan."
        await message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))
    elif parsed.clarify:
        await message.answer(parsed.clarify)
    elif parsed.debt_detected:
        await message.answer("Qarz yozuvlari alohida bo'lim bo'ladi va hali ulanmagan, shuning uchun hech narsa saqlanmadi (xarajat sifatida ham yozmadim).")
    elif any(r for r in parsed.records):
        pass  # duplicate delivery of an already processed message: stay silent
    else:
        await message.answer(
            "Hozircha faqat xarajat va daromadni saqlay olaman, masalan: <i>35 ming ovqatga ishlatdim</i>. "
            "Boshqa bo'limlar (namoz, ovqatlanish, o'qish...) keyingi bosqichlarda ulanadi. Hech narsa saqlanmadi."
        )


@router.message()
async def other(message: Message) -> None:
    await message.answer("Hozircha faqat matnli xabarlarni tushunaman. Hech narsa saqlanmadi.")
