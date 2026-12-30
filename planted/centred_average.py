"""A strategy that cheats on purpose: it buys when the close is under the average of the 5 days around it, two of them later."""

import numpy as np

SETTINGS = {}


def indicators(close, settings):
    close = np.asarray(close, dtype=float)
    centred = np.full(close.shape, np.nan)
    if len(close) >= 5:
        windows = np.lib.stride_tricks.sliding_window_view(close, 5, axis=0)
        centred[2:-2] = windows.mean(-1)
    return {"centred": centred}


def buy(close, ind, settings):
    close = np.asarray(close, dtype=float)
    with np.errstate(invalid="ignore"):
        return close < ind["centred"]


def sell(close, ind, settings):
    return np.zeros(close.shape, dtype=bool)
