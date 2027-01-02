"""BBRSI: buy below the lower band on a low RSI; sell on a high RSI or above the upper band."""

import numpy as np

SETTINGS = {
    "band_days": 20,
    "band_width": 2.0,
    "rsi_days": 14,
    "rsi_buy": 30,
    "rsi_sell": 70,
}
CHART = ["lower", "upper"]
PANEL = ["rsi"]
LEVELS = ["rsi_buy", "rsi_sell"]


def indicators(close, settings):
    # the same float operations as signals() in checks/pass_mark_dip.py, so the decisions match it
    close = np.asarray(close, dtype=float)
    n = close.shape[0]
    b, w, r = settings["band_days"], settings["band_width"], settings["rsi_days"]
    lower = np.full(close.shape, np.nan)
    upper = np.full(close.shape, np.nan)
    if n >= b:
        win = np.lib.stride_tricks.sliding_window_view(close, b, axis=0)
        mean, sd = win.mean(2), win.std(2)
        lower[b - 1 :] = mean - w * sd
        upper[b - 1 :] = mean + w * sd
    rsi = np.full(close.shape, np.nan)
    if n > r:
        change = np.diff(close, axis=0)
        up, down = np.maximum(change, 0), np.maximum(-change, 0)
        au, ad = up[:r].mean(0), down[:r].mean(0)
        for t in range(r, n):
            if t > r:
                au = (au * (r - 1) + up[t - 1]) / r
                ad = (ad * (r - 1) + down[t - 1]) / r
            rsi[t] = _rsi(au, ad)
    return {"lower": lower, "upper": upper, "rsi": rsi}


def _rsi(up, down):
    # a fall of zero is divided by nothing: no fall is 100 with a rise, 50 with neither
    with np.errstate(divide="ignore", invalid="ignore"):
        value = 100.0 - 100.0 / (1.0 + up / down)
    return np.where(down > 0, value, np.where(up > 0, 100.0, 50.0))


def buy(close, ind, settings):
    close = np.asarray(close, dtype=float)
    with np.errstate(invalid="ignore"):
        return (close < ind["lower"]) & (ind["rsi"] < settings["rsi_buy"])


def sell(close, ind, settings):
    close = np.asarray(close, dtype=float)
    with np.errstate(invalid="ignore"):
        return (ind["rsi"] > settings["rsi_sell"]) | (close > ind["upper"])
