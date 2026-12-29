"""A strategy that decides only the days and shares its settings name, for the tester's tests."""

import numpy as np

SETTINGS = {"buy": [[1, 1], [5, 1], [4, 2]], "sell": [[3, 1], [6, 1]]}


def indicators(close, settings):
    return {}


def buy(close, ind, settings):
    return _listed(close, settings["buy"])


def sell(close, ind, settings):
    return _listed(close, settings["sell"])


def _listed(close, pairs):
    # days and shares count from 1; a pair past the last day or share decides nothing
    close = np.asarray(close)
    decided = np.zeros(close.shape, dtype=bool)
    for day, share in pairs:
        if day <= close.shape[0] and share <= close.shape[1]:
            decided[day - 1, share - 1] = True
    return decided
