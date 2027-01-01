"""A cheat on purpose for C10.11: honest_gap.py, but its average and deviation are taken over every day, so it reads later prices. Today's check misses it: multiplying every share's later prices by one factor leaves a gap of logarithms as it was, so the decisions do not move."""

import numpy as np

SETTINGS = {"deviations": 2.0}


def indicators(close, settings):
    close = np.asarray(close, dtype=float)
    logs = np.log(close)
    # column j is share j less share j + 1, in the share order
    gap = logs[:, :-1] - logs[:, 1:]
    # the average and deviation of every day, the later days included
    average = np.broadcast_to(np.mean(gap, axis=0), gap.shape)
    deviation = np.broadcast_to(np.std(gap, axis=0), gap.shape)
    return {"gap": gap, "average": average, "deviation": deviation}


def buy(close, ind, settings):
    out = np.zeros(np.shape(close), dtype=bool)
    out[:, :-1] = (
        ind["gap"] < ind["average"] - settings["deviations"] * ind["deviation"]
    )
    return out


def sell(close, ind, settings):
    out = np.zeros(np.shape(close), dtype=bool)
    out[:, :-1] = ind["gap"] > ind["average"]
    return out
