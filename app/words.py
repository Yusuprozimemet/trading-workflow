"""The labels of the summary's fields, and the texts of its amounts and chances."""

import decimal

LABELS = {
    "verdict": "Verdict",
    "trades": "Trades",
    "above_holding": "More than holding",
    "above_holding_costs_doubled": "More than holding, costs doubled",
    "holding": "Holding made",
    "luck": "Chance of luck",
    "limit": "Limit for luck",
    "try_number": "Try",
    "outcome": "Outcome",
    "rule": "Rule",
    "reason": "Reason",
    "pass_mark": "Pass mark",
    "strategy": "Strategy file",
    "settings": "Settings",
    "shares": "Shares",
    "day": "Day",
    "fingerprint": "Fingerprint",
    "share": "Share",
    "bought": "Bought",
    "bought_at": "Bought at",
    "sold": "Sold",
    "sold_at": "Sold at",
    "profit": "Profit",
    "profit_costs_doubled": "Profit, costs doubled",
    "side": "Side",
}


def _number(value):
    # a text or a float, as the record holds it; nan and inf are no amounts of money
    try:
        number = decimal.Decimal(str(value).strip())
    except decimal.InvalidOperation:
        raise ValueError(f"not a number: {value!r}") from None
    if not number.is_finite():
        raise ValueError(f"not a number: {value!r}")
    return number


def money(text):
    """An amount to the cent, half up, with a comma every three digits; never a minus on zero."""
    q = _number(text).quantize(decimal.Decimal("0.01"), rounding=decimal.ROUND_HALF_UP)
    if q == 0:
        q = abs(q)
    return format(q, ",.2f")


def chance(number):
    """A chance as a percentage with two significant digits, half up, and no exponent."""
    p = _number(number) * 100
    if p == 0:
        return "0%"
    q = p.quantize(decimal.Decimal(1).scaleb(p.adjusted() - 1), decimal.ROUND_HALF_UP)
    # 9.96 rounds to 10.0, three digits: a second pass keeps two of them, as 10
    if q.adjusted() != p.adjusted():
        q = q.quantize(
            decimal.Decimal(1).scaleb(q.adjusted() - 1), decimal.ROUND_HALF_UP
        )
    return format(q, "f") + "%"
