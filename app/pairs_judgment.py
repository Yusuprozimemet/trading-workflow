"""The judgment of a pairs run: its pairs, its profit after costs, its profit with costs doubled and its luck.

A pairs idea is judged on its own profit, not against holding the shares as a dip idea is
(`above_holding` in `app/verdict.py`): a pair has no holding to be compared with.
"""

import datetime
import pathlib
from decimal import ROUND_HALF_UP, Decimal
from typing import NamedTuple

from app.pair_prices import invent_pairs
from app.strategy import load
from app.tester import run
from app.verdict import FAIL, NOT_ENOUGH, PASS, _changes, luck, verdict


class Judgment(NamedTuple):
    pairs: int  # the trades whose side is "short": one a pair
    profit: Decimal  # result.profit
    profit_costs_doubled: Decimal  # result.profit_costs_doubled
    daily: list  # each day's change of the value, Decimals
    luck: float  # luck(daily)


def judgment_of(result, prices):
    """The judgment of one Result of `app.tester.run` on these prices."""
    values = [d.value for d in result.days]
    daily = _changes(values, result.amount * len(prices.shares))
    pairs = sum(1 for trade in result.trades if trade.side == "short")
    return Judgment(
        pairs, result.profit, result.profit_costs_doubled, daily, luck(daily)
    )


def pairs_verdict(judgment, the_limit):
    """The verdict of a pairs judgment at this limit."""
    return verdict(
        judgment.pairs,
        judgment.profit,
        judgment.profit_costs_doubled,
        judgment.luck,
        the_limit,
    )


def trial(kind, first_seed, the_limit):
    """Pass, fail and not enough counts over 100 invented pairs sets, and the average pairs."""
    root = pathlib.Path(__file__).resolve().parent.parent
    strategy = load(root / "strategies" / "pairs.py")
    counts = {PASS: 0, FAIL: 0, NOT_ENOUGH: 0}
    total = 0
    for seed in range(first_seed, first_seed + 100):
        prices = invent_pairs(seed, kind)
        result = run(strategy, prices, first=datetime.date(2024, 11, 1))
        judgment = judgment_of(result, prices)
        got = pairs_verdict(judgment, the_limit)
        counts[got] += 1
        total += judgment.pairs
    average = (Decimal(total) / 100).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    return counts[PASS], counts[FAIL], counts[NOT_ENOUGH], average
