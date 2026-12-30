"""Checks whether a strategy's decisions change when the prices after a day are changed: a strategy that reads the future does."""

import numpy as np

from app.tester import _decisions

FACTORS = ((2.0, "doubled"), (0.5, "halved"))
FIRST_DAY = 30  # day 31 counted from 1
STEP = 397


def uses_the_future(strategy, prices, settings=None):
    if settings is None:
        settings = strategy.settings
    base = _decide(strategy, prices, prices.closes, settings)
    for d in _days_checked(len(prices.days)):
        for factor, word in FACTORS:
            # the later prices move and the earlier ones stay, so a decision on day d
            # that moves with them has read a price after d
            closes = prices.closes.astype(float)
            closes[d + 1 :] *= factor
            changed = _decide(strategy, prices, closes, settings)
            reason = _first_change(prices, base, changed, d, word)
            if reason is not None:
                return reason
    return None


def _days_checked(n):
    days = list(range(FIRST_DAY, n - 1, STEP)) + [n - 2]
    return sorted(set(days))


def _decide(strategy, prices, closes, settings):
    # each call gets its own copy, so a strategy that writes into its input cannot change the next run
    count = len(prices.days)
    ind = strategy.indicators(closes.copy(), settings)
    buy = strategy.buy(closes.copy(), ind, settings)
    sell = strategy.sell(closes.copy(), ind, settings)
    return (
        _decisions(strategy.name, "buy", buy, count),
        _decisions(strategy.name, "sell", sell, count),
    )


def _first_change(prices, base, changed, d, word):
    (buy, sell), (buy2, sell2) = base, changed
    buy_differs = buy[: d + 1] != buy2[: d + 1]
    sell_differs = sell[: d + 1] != sell2[: d + 1]
    differs = buy_differs | sell_differs
    rows = np.flatnonzero(differs.any(axis=1))
    if len(rows) == 0:
        return None
    t = rows[0]
    j = np.flatnonzero(differs[t])[0]
    kind = "buy" if buy_differs[t, j] else "sell"
    return (
        f"used the future: the decision to {kind} {prices.shares[j]} "
        f"on {prices.days[t].isoformat()} changes when later prices are {word}"
    )
