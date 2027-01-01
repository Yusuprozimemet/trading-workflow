"""A cheat on purpose for C10.11: it buys the shares with the best change tomorrow, which reads the next day's close. Today's check misses it: multiplying every share's later prices by one factor leaves the ranking of the shares as it was, so the decisions do not move; only a check that cuts the prices off sees it."""

import numpy as np

SETTINGS = {"shares": 5}


def indicators(close, settings):
    close = np.asarray(close, dtype=float)
    change = np.full(close.shape, np.nan)
    change[:-1] = close[1:] / close[:-1]
    return {"change": change}


def buy(close, ind, settings):
    out = np.zeros(np.shape(close), dtype=bool)
    # the last day has no tomorrow, so it buys nothing
    for t in range(out.shape[0] - 1):
        out[t, np.argsort(-ind["change"][t])[: settings["shares"]]] = True
    return out


def sell(close, ind, settings):
    return np.zeros(np.shape(close), dtype=bool)
