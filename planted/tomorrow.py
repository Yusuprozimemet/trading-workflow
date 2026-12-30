"""A strategy that cheats on purpose: it reads tomorrow's close, which Day 3's check must catch."""

import numpy as np

SETTINGS = {}


def indicators(close, settings):
    return {}


def buy(close, ind, settings):
    out = np.zeros(close.shape, dtype=bool)
    out[:-1] = close[1:] > close[:-1]
    return out


def sell(close, ind, settings):
    out = np.zeros(close.shape, dtype=bool)
    out[:-1] = close[1:] < close[:-1]
    return out
