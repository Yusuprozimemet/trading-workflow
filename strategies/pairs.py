"""Pairs: each pair's gap of logarithms is traded back to its average, in either direction."""

import numpy as np

SETTINGS = {"days": 60, "wide": 2.0}
PANEL = ["gap", "average", "upper", "lower"]


def indicators(close, settings):
    close = np.asarray(close, dtype=float)
    n = close.shape[1]
    if n % 2:
        raise ValueError(f"pairs needs an even number of shares, not {n}")
    # a log gap: an equal move in both shares leaves the gap where it was
    gap = np.log(close[:, 0::2]) - np.log(close[:, 1::2])
    days = settings["days"]
    average = np.full(gap.shape, np.nan)
    deviation = np.full(gap.shape, np.nan)
    if gap.shape[0] >= days:
        win = np.lib.stride_tricks.sliding_window_view(gap, days, axis=0)
        average[days - 1 :] = win.mean(2)
        deviation[days - 1 :] = win.std(2, ddof=1)
    upper = average + settings["wide"] * deviation
    lower = average - settings["wide"] * deviation
    # one column a share, so the first pair's numbers sit in both of its columns
    return {
        "gap": np.repeat(gap, 2, axis=1),
        "average": np.repeat(average, 2, axis=1),
        "upper": np.repeat(upper, 2, axis=1),
        "lower": np.repeat(lower, 2, axis=1),
    }


def _signals(ind, settings):
    # the even columns hold one column a pair, the first share's
    gap, average = ind["gap"][:, 0::2], ind["average"][:, 0::2]
    upper, lower = ind["upper"][:, 0::2], ind["lower"][:, 0::2]
    # nan compares false, so a day before the window has no decision
    with np.errstate(invalid="ignore"):
        dear = gap > upper
        cheap = gap < lower
        above = gap >= average
        below = gap <= average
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
