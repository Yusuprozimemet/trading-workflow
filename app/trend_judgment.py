"""The pass mark of dip tried on invented trend prices, with strategies/macd.py.

A trend idea is judged as a dip idea is, against holding the same shares (`above_holding` in
`app/verdict.py`).
"""

import datetime
import pathlib
from decimal import ROUND_HALF_UP, Decimal

from app.prices import invent
from app.strategy import load
from app.tester import run
from app.trend_prices import invent_trend
from app.verdict import FAIL, NOT_ENOUGH, PASS, above_holding, luck, verdict


def trial(kind, first_seed, the_limit):
    """Pass, fail and not enough counts over 100 invented sets, and the average trades."""
    root = pathlib.Path(__file__).resolve().parent.parent
    macd = load(root / "strategies" / "macd.py")
    counts = {PASS: 0, FAIL: 0, NOT_ENOUGH: 0}
    total = 0
    for seed in range(first_seed, first_seed + 100):
        if kind == "random":
            prices = invent(seed, "random")
        elif kind == "trend":
            prices = invent_trend(seed)
        else:
            raise ValueError(f"no trend trial of {kind}")
        result = run(macd, prices, first=datetime.date(2024, 11, 1))
        above = above_holding(result, prices)
        got = verdict(
            len(result.trades),
            above.profit,
            above.profit_costs_doubled,
            luck(above.daily),
            the_limit,
        )
        counts[got] += 1
        total += len(result.trades)
    average = (Decimal(total) / 100).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    return counts[PASS], counts[FAIL], counts[NOT_ENOUGH], average
