"""Checks whether a strategy's decisions change when the prices after a day are changed, or are taken away: a strategy that reads the future does."""

import numpy as np

from app.tester import _asked, _decisions

FACTORS = ((2.0, "doubled"), (0.5, "halved"))
FIRST_DAY = 30  # day 31 counted from 1
STEP = 397
DECISIONS = ("buy", "sell", "short", "cover")


def uses_the_future(strategy, prices, settings=None):
    if settings is None:
        settings = strategy.settings
    base = _decide(strategy, prices, prices.closes, settings)
    check = (strategy, prices, settings, base)
    return _later_prices_changed(*check) or _cut_off(*check)


def _later_prices_changed(strategy, prices, settings, base):
    for d in _days_checked(len(prices.days)):
        for factor, word in FACTORS:
            # the later prices move and the earlier ones stay, so a decision on day d
            # that moves with them has read a price after d
            closes = prices.closes.astype(float)
            closes[d + 1 :] *= factor
            changed = _decide(strategy, prices, closes, settings)
            found = _first_difference(
                prices, [a[: d + 1] for a in base], [a[: d + 1] for a in changed]
            )
            if found is not None:
                return f"used the future: {found} changes when later prices are {word}"
    return None


def _cut_off(strategy, prices, settings, base):
    for d in _days_checked(len(prices.days)):
        # the prices after day d are taken away: decisions on the days up to d, worked out
        # from those days alone, must equal those worked out from every day
        cut = _decide(strategy, prices, prices.closes[: d + 1], settings)
        earlier = [whole[: d + 1] for whole in base]
        found = _first_difference(prices, earlier, cut)
        if found is not None:
            return (
                f"used the future: {found} changes when the prices after "
                f"{prices.days[d].isoformat()} are taken away"
            )
    return None


def _days_checked(n):
    days = list(range(FIRST_DAY, n - 1, STEP)) + [n - 2]
    return sorted(set(days))


def _decide(strategy, prices, closes, settings):
    # each call gets its own copy, so a strategy that writes into its input cannot change the next run
    count = len(closes)
    ind = strategy.indicators(closes.copy(), settings)
    buy = strategy.buy(closes.copy(), ind, settings)
    sell = strategy.sell(closes.copy(), ind, settings)
    short = _asked(strategy, "short", closes.copy(), ind, settings)
    cover = _asked(strategy, "cover", closes.copy(), ind, settings)
    return (
        _decisions(strategy.name, "buy", buy, count),
        _decisions(strategy.name, "sell", sell, count),
        short,
        cover,
    )


def _first_difference(prices, ours, theirs):
    # the first day, then the first share, then the first kind of decision that differs
    differs = np.stack([a != b for a, b in zip(ours, theirs)])
    where = np.argwhere(differs.transpose(1, 2, 0))
    if len(where) == 0:
        return None
    t, j, k = where[0]
    return (
        f"the decision to {DECISIONS[k]} {prices.shares[j]} "
        f"on {prices.days[t].isoformat()}"
    )
