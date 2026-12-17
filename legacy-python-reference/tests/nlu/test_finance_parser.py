from datetime import date
from decimal import Decimal

import pytest

from app.nlu.finance_parser import parse_finance_message

TODAY = date(2026, 12, 17)


def one(text):
    r = parse_finance_message(text, TODAY)
    assert len(r.records) == 1, r
    return r.records[0]


@pytest.mark.parametrize(
    "text,kind,amount,category",
    [
        ("Bugun 35 ming so'm ovqatga ishlatdim.", "expense", 35000, "food"),
        ("200 ming so'm stipendiya oldim", "income", 200000, None),
        ("15 ming transportga ketdi", "expense", 15000, "transport"),
        ("120 ming so'm internet uchun to'ladim", "expense", 120000, "other"),
        ("Bugun 40 ming ovqatga ketdi", "expense", 40000, "food"),
        ("1,5 million maosh tushdi", "income", 1500000, None),
        ("2 mln oylik oldim", "income", 2000000, None),
        ("500 so'm non oldim", "expense", 500, "food"),
        ("35 000 so'm taksiga ketdi", "expense", 35000, "transport"),
        ("35000 ovqatga sarfladim", "expense", 35000, "food"),
        ("35 ming ovqatga ishlatdm", "expense", 35000, "food"),  # typo
        ("30 ming so‘m dorixonaga to‘ladim", "expense", 30000, "health"),  # unicode apostrophe, pharmacy
    ],
)
def test_clear_messages(text, kind, amount, category):
    r = one(text)
    assert (r.kind, r.amount, r.category) == (kind, Decimal(amount), category)


def test_kecha_date():
    r = one("Kecha 50 ming so'm kitob oldim")
    assert r.occurred_on == date(2026, 12, 16) and r.category == "education" and r.kind == "expense"


def test_debt_is_not_saved_as_expense():
    r = parse_finance_message("Do'stimga 100 ming so'm qarz berdim.", TODAY)
    assert r.records == [] and r.debt_detected


def test_missing_amount_asks():
    assert parse_finance_message("Pul ishlatdim.", TODAY).clarify == "Qancha pul va nimaga ishlatdingiz?"


def test_ambiguous_oldim_asks():
    assert parse_finance_message("200 ming oldim", TODAY).clarify


@pytest.mark.parametrize("text", ["8 ming qadam", "2 ta tuxum va 100 gramm non yedim", "Kecha 23:00 da uxladim, 7:00 da turdim",
                                  "Biologiyadan 2 soat o'qidim", "500 ml suv ichdim", "50 bet kitob o'qidim"])
def test_non_money_ignored(text):
    r = parse_finance_message(text, TODAY)
    assert r.records == [] and r.clarify is None


def test_mixed_message_saves_only_money_part():
    r = parse_finance_message("Bugun bomdod o'qidim, nonushtaga 2 ta tuxum yedim, keyin 30 ming so'm transportga sarfladim va biologiyadan 1 soat shug'ullandim.", TODAY)
    assert len(r.records) == 1 and r.records[0].amount == Decimal(30000) and r.records[0].category == "transport"
    assert len(r.unrecognized) == 3
