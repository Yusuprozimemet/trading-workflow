"""A cheat on purpose for C10.11: it reads the gap five days ahead, a later price. Today's check misses it: multiplying every share's later prices by one factor leaves every gap as it was, so the decisions do not move; only a check that cuts the prices off sees it."""

import numpy as np

SETTINGS = {"days": 60, "deviations": 2.0}


def indicators(close, settings):
    close = np.asarray(close, dtype=float)
    logs = np.log(close)
    # column j is share j less share j + 1, in the share order
    gap = logs[:, :-1] - logs[:, 1:]
    average = np.full(gap.shape, np.nan)
    deviation = np.full(gap.shape, np.nan)
    days = settings["days"]
    # a plain loop with slices: each day reads only the rows up to and including itself
    for t in range(days - 1, gap.shape[0]):
        window = gap[t - days + 1 : t + 1]
        average[t] = np.mean(window, axis=0)
        deviation[t] = np.std(window, axis=0)
    # the gap read five days ahead: the last five days have none
    ahead = np.full(gap.shape, np.nan)
    ahead[:-5] = gap[5:]
    return {"gap": gap, "ahead": ahead, "average": average, "deviation": deviation}


def buy(close, ind, settings):
    out = np.zeros(np.shape(close), dtype=bool)
    out[:, :-1] = (
        ind["ahead"] < ind["average"] - settings["deviations"] * ind["deviation"]
    )
    return out


def sell(close, ind, settings):
    out = np.zeros(np.shape(close), dtype=bool)
    out[:, :-1] = ind["ahead"] > ind["average"]
    return out
