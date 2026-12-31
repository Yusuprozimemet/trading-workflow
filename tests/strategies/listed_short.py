"""A strategy that decides only the days and shares its settings name, short sales included, for the tester's tests."""

import numpy as np

SETTINGS = {"buy": [], "sell": [], "short": [[1, 1]], "cover": [[4, 1]]}


def indicators(close, settings):
    return {}


def buy(close, ind, settings):
    return _listed(close, settings["buy"])


def sell(close, ind, settings):
    return _listed(close, settings["sell"])


def short(close, ind, settings):
    return _listed(close, settings["short"])


def cover(close, ind, settings):
    return _listed(close, settings["cover"])


def _listed(close, pairs):
    # days and shares count from 1; a pair past the last day or share decides nothing
    close = np.asarray(close)
    decided = np.zeros(close.shape, dtype=bool)
    for day, share in pairs:
        if day <= close.shape[0] and share <= close.shape[1]:
            decided[day - 1, share - 1] = True
    return decided
