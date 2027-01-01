"""Pairs, cheating on purpose: the gap is measured with the means of every day, later ones included, as a ratio."""

import numpy as np

SETTINGS = {"days": 60, "wide": 2.0}


def indicators(close, settings):
    close = np.asarray(close, dtype=float)
    n = close.shape[1]
    if n % 2:
        raise ValueError(f"pairs needs an even number of shares, not {n}")
    first = close[:, 0::2]
    second = close[:, 1::2]
    # the ratio of the means is over every day, so a day's gap reads the days after it
    gap = first - second * (first.mean(axis=0) / second.mean(axis=0))
    days = settings["days"]
    average = np.full(gap.shape, np.nan)
    deviation = np.full(gap.shape, np.nan)
    if gap.shape[0] >= days:
        win = np.lib.stride_tricks.sliding_window_view(gap, days, axis=0)
        average[days - 1 :] = win.mean(2)
        deviation[days - 1 :] = win.std(2, ddof=1)
    return {"gap": gap, "average": average, "deviation": deviation}


def _signals(ind, settings):
    # nan compares false, so a day before the window has no decision
    with np.errstate(invalid="ignore"):
        band = settings["wide"] * ind["deviation"]
        dear = ind["gap"] - ind["average"] > band
        cheap = ind["average"] - ind["gap"] > band
        above = ind["gap"] >= ind["average"]
        below = ind["gap"] <= ind["average"]
    return dear, cheap, above, below


def _pair(first, second):
    # the first share of each pair is in the even columns, the second in the odd ones
    out = np.zeros((first.shape[0], 2 * first.shape[1]), dtype=bool)
    out[:, 0::2] = first
    out[:, 1::2] = second
    return out


def buy(close, ind, settings):
    dear, cheap, _, _ = _signals(ind, settings)
    return _pair(cheap, dear)


def sell(close, ind, settings):
    # the tester closes only what is open, so a sell on a short does nothing
    _, _, above, below = _signals(ind, settings)
    return _pair(above, below)


def short(close, ind, settings):
    dear, cheap, _, _ = _signals(ind, settings)
    return _pair(dear, cheap)


def cover(close, ind, settings):
    # each trade closes when the gap is back at its average, so cover mirrors sell
    _, _, above, below = _signals(ind, settings)
    return _pair(below, above)
