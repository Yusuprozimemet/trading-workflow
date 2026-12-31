"""An honest strategy that compares neighbouring shares, for the cut-off's tests: it reads no price after the day it decides on."""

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
    return {"gap": gap, "average": average, "deviation": deviation}


def buy(close, ind, settings):
    out = np.zeros(np.shape(close), dtype=bool)
    # NaN compares False, so the first days - 1 days buy nothing; the last share is never bought
    out[:, :-1] = (
        ind["gap"] < ind["average"] - settings["deviations"] * ind["deviation"]
    )
    return out


def sell(close, ind, settings):
    out = np.zeros(np.shape(close), dtype=bool)
    # the first share is sold once its gap is back above its average
    out[:, :-1] = ind["gap"] > ind["average"]
    return out
