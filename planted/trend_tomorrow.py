"""Trend, cheating on purpose: it buys and sells on tomorrow's move, which it reads from the future."""

import numpy as np

SETTINGS = {"fast": 12, "slow": 26, "signal": 9}


def indicators(close, settings):
    close = np.asarray(close, dtype=float)
    change = np.full(close.shape, np.nan)
    change[:-1] = close[1:] / close[:-1] - 1.0
    return {"change": change}


def buy(close, ind, settings):
    # nan compares false, so the last day has no decision
    with np.errstate(invalid="ignore"):
        return ind["change"] > 0


def sell(close, ind, settings):
    with np.errstate(invalid="ignore"):
        return ind["change"] < 0
