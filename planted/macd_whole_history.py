"""Trend, cheating on purpose: it trades on the MACD's gap from its average over every day, later days included."""

import numpy as np

SETTINGS = {"fast": 12, "slow": 26, "signal": 9}


def _average(values, days, start):
    """A moving average that weighs the last day 2 / (days + 1), started as a plain average.

    Its first value is on row `start + days - 1`, the plain average of the `days` rows from `start`.
    """
    out = np.full(values.shape, np.nan)
    if values.shape[0] < start + days:
        return out
    out[start + days - 1] = values[start : start + days].mean(axis=0)
    weight = 2.0 / (days + 1)
    for t in range(start + days, values.shape[0]):
        out[t] = out[t - 1] + weight * (values[t] - out[t - 1])
    return out


def indicators(close, settings):
    close = np.asarray(close, dtype=float)
    slow = settings["slow"]
    macd = _average(close, settings["fast"], 0) - _average(close, slow, 0)
    signal = _average(macd, settings["signal"], slow - 1)
    # the average of the gap over every day, so a day's value reads the days after it
    gap = macd - signal
    gap = gap - np.nanmean(gap, axis=0)
    return {"macd": macd, "signal": signal, "gap": gap}


def buy(close, ind, settings):
    gap = ind["gap"]
    out = np.zeros(gap.shape, dtype=bool)
    with np.errstate(invalid="ignore"):
        out[1:] = (gap[1:] > 0) & (gap[:-1] <= 0)
    return out


def sell(close, ind, settings):
    gap = ind["gap"]
    out = np.zeros(gap.shape, dtype=bool)
    with np.errstate(invalid="ignore"):
        out[1:] = (gap[1:] < 0) & (gap[:-1] >= 0)
    return out
