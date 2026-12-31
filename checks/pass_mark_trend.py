"""Does the pass mark of plan.md work for a trend idea, counted against holding? Invented prices only.

A trial written with the specs of Days 9 to 13 (2026-12-31), before any code of the trend checker.
It uses the app's own tester and verdict, and its own MACD and its own trending prices, which
Day 12 builds again as `strategies/macd.py` and `invent(seed, "trend")` and compares with these.

    python -m checks.pass_mark_trend [sets]

Idea: buy when the MACD line (12 and 26 days) crosses above its signal line (9 days), sell when
it crosses below, as plan.md gives it. Each average starts as the plain average of its first days.
Worthless prices: `invent(seed, "random")`. Good prices: the same movement, but the 0.04% a day
every share gains there becomes 0.4% up or down, the direction turning every 40 days, each share
starting at its own place in the 80 days. Tuned: 27 settings tried on the older prices of a
worthless set, the best one that is good enough taken to the newer prices.
"""

import datetime
import math
import random
import sys

import numpy as np

from app.prices import FIRST, LAST, SHARES, Prices, invent, weekdays
from app.strategy import Strategy
from app.tester import run
from app.verdict import above_holding, luck, verdict

SETTINGS = {"fast": 12, "slow": 26, "signal": 9}
GRID = [
    {"fast": f, "slow": s, "signal": g}
    for f in (8, 12, 16)
    for s in (20, 26, 32)
    for g in (6, 9, 12)
]
DRIFT, STRETCH = 0.004, 40
LAST_OLDER, FIRST_NEWER = datetime.date(2024, 10, 31), datetime.date(2024, 11, 1)


def prices(seed, kind):
    """One invented set: `random` is the app's own, `trend` the same movement with a turning drift."""
    if kind == "random":
        return invent(seed, "random")
    days = weekdays(FIRST, LAST)
    n, count = len(days), len(SHARES)
    blocks = 2 * count + 1
    raw = (
        random.Random(seed)
        .getrandbits(32 * n * blocks * 4)
        .to_bytes(4 * n * blocks * 4, "little")
    )
    u = np.frombuffer(raw, dtype="<u4").reshape(n, blocks, 4) / 2.0**32
    z = (u.sum(2) - 2.0) * math.sqrt(3.0)
    r = 0.013 * (math.sqrt(0.3) * z[:, :1] + math.sqrt(0.7) * z[:, 1 : count + 1])
    # each share starts at its own day of the 80: up for 40 days, down for 40, and again
    place = np.floor(u[0, count + 1 :, 1] * 2 * STRETCH)
    up = ((np.arange(n)[:, None] + place) // STRETCH) % 2 == 0
    r = r + DRIFT * np.where(up, 1.0, -1.0)
    closes = np.round(100.0 * np.cumprod(1.0 + r, axis=0) * 100.0) / 100.0
    return Prices(seed, kind, days, list(SHARES), closes, {s: [] for s in SHARES})


def average(values, days, start):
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
    macd = average(close, settings["fast"], 0) - average(close, slow, 0)
    return {"macd": macd, "signal": average(macd, settings["signal"], slow - 1)}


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


MACD = Strategy("checks/pass_mark_trend.py", SETTINGS, indicators, buy, sell, [])


def final(prices_, settings):
    """The verdict of one final test on the newer prices, and its number of trades."""
    result = run(MACD, prices_, settings, first=FIRST_NEWER)
    above = above_holding(result, prices_)
    got = verdict(
        len(result.trades),
        above.profit,
        above.profit_costs_doubled,
        luck(above.daily),
        0.05,
    )
    return got, len(result.trades)


def older(prices_):
    count = sum(1 for day in prices_.days if day <= LAST_OLDER)
    return prices_._replace(days=prices_.days[:count], closes=prices_.closes[:count])


def best_on_older(prices_):
    """The setting of GRID with the most above holding on the older prices, if any is good enough."""
    old, best = older(prices_), None
    for settings in GRID:
        result = run(MACD, old, settings)
        above = above_holding(result, old)
        good = len(result.trades) >= 30 and above.profit > 0
        if good and (best is None or above.profit > best[0]):
            best = (above.profit, settings)
    return None if best is None else best[1]


def trial(kind, first_seed, sets, tuned=False):
    counts = {"pass": 0, "fail": 0, "not enough evidence": 0, "never good enough": 0}
    trades = 0
    for seed in range(first_seed, first_seed + sets):
        prices_ = prices(seed, kind)
        settings = best_on_older(prices_) if tuned else SETTINGS
        if settings is None:
            counts["never good enough"] += 1
            continue
        got, number = final(prices_, settings)
        counts[got] += 1
        trades += number
    reached = sets - counts["never good enough"]
    return counts, (trades // reached if reached else 0)


if __name__ == "__main__":
    sets = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    for name, kind, first_seed, tuned in (
        ("worthless", "random", 1000, False),
        ("tuned, 27 settings", "random", 1000, True),
        ("good", "trend", 5000, False),
    ):
        counts, trades = trial(kind, first_seed, sets, tuned)
        shown = ", ".join(f"{word} {number}" for word, number in counts.items())
        print(f"{name}: {shown} of {sets}; {trades} trades on average in a final test")
