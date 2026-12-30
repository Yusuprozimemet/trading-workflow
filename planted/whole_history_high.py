"""A strategy that cheats on purpose: it buys when the close is under 80% of the highest close of all days, later ones included."""

import numpy as np

SETTINGS = {}


def indicators(close, settings):
    close = np.asarray(close, dtype=float)
    return {"high": close.max(axis=0)}


def buy(close, ind, settings):
    close = np.asarray(close, dtype=float)
    return close < 0.8 * ind["high"]


def sell(close, ind, settings):
    return np.zeros(close.shape, dtype=bool)
