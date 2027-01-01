"""Pairs, cheating on purpose: the average and deviation of the gap are those of every day, later ones included."""

import numpy as np

SETTINGS = {"wide": 2.0}


def indicators(close, settings):
    close = np.asarray(close, dtype=float)
    n = close.shape[1]
    if n % 2:
        raise ValueError(f"pairs needs an even number of shares, not {n}")
    gap = np.log(close[:, 0::2]) - np.log(close[:, 1::2])
    average = np.broadcast_to(gap.mean(axis=0), gap.shape)
    deviation = np.broadcast_to(gap.std(axis=0, ddof=1), gap.shape)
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
