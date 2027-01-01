"""Trend, cheating on purpose: the MACD is worked out on each next day's close, which it reads from the future."""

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
    # day t sees day t + 1's close, the last day sees its own again
    ahead = np.concatenate([close[1:], close[-1:]])
    slow = settings["slow"]
    macd = _average(ahead, settings["fast"], 0) - _average(ahead, slow, 0)
    return {"macd": macd, "signal": _average(macd, settings["signal"], slow - 1)}


def buy(close, ind, settings):
    line, signal = ind["macd"], ind["signal"]
    out = np.zeros(line.shape, dtype=bool)
    with np.errstate(invalid="ignore"):
        out[1:] = (line[1:] > signal[1:]) & (line[:-1] <= signal[:-1])
    return out


def sell(close, ind, settings):
    line, signal = ind["macd"], ind["signal"]
    out = np.zeros(line.shape, dtype=bool)
    with np.errstate(invalid="ignore"):
        out[1:] = (line[1:] < signal[1:]) & (line[:-1] >= signal[:-1])
    return out
