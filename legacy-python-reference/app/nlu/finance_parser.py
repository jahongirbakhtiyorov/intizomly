"""Rule-based finance understanding for Uzbek (Latin) messages. No LLM; deterministic and testable.

Only income/expense are handled here. Debts are detected and refused (never saved as expense).
"""
import difflib
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal

_APOS = str.maketrans({"ʻ": "'", "ʼ": "'", "‘": "'", "’": "'", "`": "'", "´": "'"})

_NUM = r"(?P<num>\d{1,3}(?:[ \u00a0]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)"
_UNIT = r"(?:\s*(?P<unit>mingta|ming|mln|million|millon|k|so'm|som|sum|uzs)\b)?"
_AMOUNT_RE = re.compile(_NUM + _UNIT)
_MULT = {"mingta": 1000, "ming": 1000, "k": 1000, "mln": 10**6, "million": 10**6, "millon": 10**6}

# A number followed by one of these is not money ("8 ming qadam", "200 gramm", "2 soat").
_NON_MONEY_NEXT = {
    "qadam", "qadamga", "gramm", "gr", "g", "kg", "kilogramm", "ml", "litr", "l", "kilometr", "km", "metr",
    "daqiqa", "minut", "soat", "bet", "sahifa", "ta", "dona", "stakan", "kun", "hafta", "oy", "yil", "marta",
    "savol", "test", "so'z", "yoshda", "kalima",
}

EXPENSE_VERBS = ["ishlatdim", "sarfladim", "ketdi", "to'ladim", "xarajat", "sotib", "berdim", "sarf"]
STRONG_MONEY_VERBS = ["ishlatdim", "sarfladim", "to'ladim", "xarajat"]
INCOME_WORDS = ["stipendiya", "maosh", "oylik", "daromad", "bonus", "avans", "pensiya", "tushdi", "topdim"]
BUY_VERBS = ["oldim", "olindi"]
DEBT_WORDS = ["qarz", "qarzga", "qarzim", "qarzimni"]

_CATEGORY_STEMS = {
    "food": ["ovqat", "non", "go'sht", "gosht", "market", "restoran", "kafe", "tushlik", "nonushta", "choy",
             "meva", "sabzavot", "osh", "lag'mon", "somsa", "bozor"],
    "transport": ["transport", "taksi", "avtobus", "metro", "benzin", "yo'l", "yol"],
    "education": ["kitob", "kurs", "o'qish", "oqish", "maktab", "universitet", "daftar", "repetitor", "dars"],
    "shopping": ["kiyim", "poyabzal", "do'kon", "dokon"],
    "health": ["dori", "shifokor", "apteka", "davolan", "kasalxona"],
    "entertainment": ["kino", "o'yin", "oyin", "konsert", "teatr"],
    "family": ["oila", "ota", "ona", "aka", "opa", "singil", "uka", "bola"],
}
CATEGORY_LABEL_UZ = {
    "food": "Ovqat", "transport": "Transport", "education": "Ta'lim", "shopping": "Xarid", "health": "Salomatlik",
    "entertainment": "Ko'ngilochar", "family": "Oila", "other": "Boshqa",
}
_STOP = {"bugun", "kecha", "so'm", "som", "sum", "pul", "ming", "ta", "bir", "men", "ga", "dan", "uchun", "oldim",
         "olindi", "ni", "va", "ham", "yana", "juda", "shu"}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().translate(_APOS)).strip()


def _tokens(s: str) -> list[str]:
    return re.findall(r"[a-z']+", s)


def _has(tokens: list[str], vocab: list[str]) -> bool:
    for t in tokens:
        if t in vocab:
            return True
        if len(t) >= 5 and difflib.get_close_matches(t, vocab, n=1, cutoff=0.82):
            return True
    return False


def _category(tokens: list[str]) -> str:
    for cat, stems in _CATEGORY_STEMS.items():
        for t in tokens:
            if any(t == s or (len(s) >= 3 and t.startswith(s)) for s in stems):
                return cat
    return "other"


def _amounts(clause: str) -> list[tuple[Decimal, bool]]:
    found: list[tuple[Decimal, bool]] = []
    for m in _AMOUNT_RE.finditer(clause):
        before = clause[m.start() - 1] if m.start() > 0 else ""
        after_char = clause[m.end(): m.end() + 1]
        if before == ":" or after_char == ":":
            continue  # a time such as 23:00
        nxt = re.match(r"\s*([a-z']+)", clause[m.end():])
        if nxt and nxt.group(1) in _NON_MONEY_NEXT:
            continue
        raw = m.group("num").replace("\u00a0", "").replace(" ", "")
        raw = raw.replace(",", "") if re.fullmatch(r"\d+,\d{3}", raw) else raw.replace(",", ".")
        value = Decimal(raw) * _MULT.get(m.group("unit") or "", 1)
        found.append((value, bool(m.group("unit"))))
    return found


@dataclass
class ParsedFinance:
    kind: str  # income | expense
    amount: Decimal
    category: str | None
    description: str
    occurred_on: date


@dataclass
class FinanceParse:
    records: list[ParsedFinance] = field(default_factory=list)
    clarify: str | None = None
    debt_detected: bool = False
    unrecognized: list[str] = field(default_factory=list)


def _parse_clause(clause: str, default_day: date, today: date):
    tokens = _tokens(clause)
    if _has(tokens, DEBT_WORDS):
        return "debt"
    amounts = _amounts(clause)
    income = _has(tokens, INCOME_WORDS)
    exp_verb = _has(tokens, EXPENSE_VERBS)
    buy = _has(tokens, BUY_VERBS)
    if not amounts:
        if _has(tokens, STRONG_MONEY_VERBS):
            return ("clarify", "Qancha pul va nimaga ishlatdingiz?")
        return None
    if len(amounts) > 1:
        return ("clarify", "Bir nechta summa topildi. Iltimos, har birini alohida yozing.")
    value, has_unit = amounts[0]
    if not has_unit and not (income or exp_verb or buy or "pul" in tokens or "so'm" in tokens):
        return None
    if not has_unit and value < 100:
        return None
    if value <= 0:
        return None

    cat = _category(tokens)
    rest = [t for t in tokens if t not in _STOP]
    if income:
        kind, category = "income", None
    elif exp_verb or cat != "other":
        kind, category = "expense", cat
    elif buy and rest:
        kind, category = "expense", cat
    else:
        return ("clarify", "Bu pul tushumimi yoki xarajatmi? Masalan: '200 ming stipendiya oldim' yoki '50 ming kitob oldim'.")

    day = default_day
    if "kecha" in tokens:
        day = today - timedelta(days=1)
    elif "bugun" in tokens:
        day = today
    return ParsedFinance(kind, value, category, clause.strip(), day)


_SPLIT = re.compile(r"(?<!\d),|,(?!\d)|;|\bkeyin\b|\bva\b|\bhamda\b")


def parse_finance_message(text: str, today: date) -> FinanceParse:
    norm = normalize(text)
    tokens_all = _tokens(norm)
    default_day = today - timedelta(days=1) if ("kecha" in tokens_all and "bugun" not in tokens_all) else today
    result = FinanceParse()
    for raw_clause in _SPLIT.split(norm):
        clause = raw_clause.strip()
        if not clause:
            continue
        out = _parse_clause(clause, default_day, today)
        if out is None:
            result.unrecognized.append(clause)
        elif out == "debt":
            result.debt_detected = True
        elif isinstance(out, tuple):
            result.clarify = result.clarify or out[1]
        else:
            result.records.append(out)
    return result
