"""Does the pass mark of plan.md work for a dip idea, counted against holding? Invented prices only.

A first try, written from plan.md before any code of the app (2026-12-29). It is not the app's tester.

    python checks/pass_mark_dip.py [sets]

Prices: every weekday from 4 Jan 2016 to 31 Dec 2026, twenty shares, 0.04% up a day on average,
1.3% daily movement of which 30% is shared by all shares. "Good" prices add the effect: about once
in 60 days a share falls 10% in a day and gains 0.8% on each of the next 10 days.
Idea: BBRSI as plan.md gives it, 1,000 a trade, traded at the next day's close, 0.1% an order.
Older prices: the first 2,304 days. Newer: the last 565. Luck: Student's t on the daily profit
above holding, one-sided, 5%.
"""

import random
import sys
from math import sqrt

import numpy as np

DAYS, OLD, SHARES, AMOUNT, COST = 2869, 2304, 20, 1000.0, 0.001
GRID = [(b, w, r) for b in (10, 20, 30) for w in (1.5, 2.0, 2.5) for r in (25, 30, 35)]
TEXTBOOK = (20, 2.0, 30)


def prices(seed, good):
    """One invented set: closing prices, days x shares, in whole cents."""
    blocks = 2 * SHARES + 1
    raw = (
        random.Random(seed)
        .getrandbits(32 * DAYS * blocks * 4)
        .to_bytes(4 * DAYS * blocks * 4, "little")
    )
    u = np.frombuffer(raw, dtype="<u4").reshape(DAYS, blocks, 4) / 2.0**32
    z = (u.sum(2) - 2.0) * sqrt(3.0)
    r = 0.0004 + 0.013 * (sqrt(0.3) * z[:, :1] + sqrt(0.7) * z[:, 1 : SHARES + 1])
    if good:
        fall = u[:, SHARES + 1 :, 0] < 1 / 60
        r = r - 0.10 * fall
        for k in range(1, 11):
            r[k:] += 0.008 * fall[:-k]
    return np.round(100.0 * np.cumprod(1.0 + r, axis=0) * 100.0) / 100.0


def signals(close, band_days, width, rsi_buy, rsi_days=14, rsi_sell=70):
    """Buy and sell decisions for each day and column, from that day's close and earlier ones only."""
    n = close.shape[0]
    win = np.lib.stride_tricks.sliding_window_view(close, band_days, axis=0)
    mean, sd = np.full(close.shape, np.nan), np.full(close.shape, np.nan)
    mean[band_days - 1 :], sd[band_days - 1 :] = win.mean(2), win.std(2)
    change = np.diff(close, axis=0)
    up, down = np.maximum(change, 0), np.maximum(-change, 0)
    rsi = np.full(close.shape, np.nan)
    au, ad = up[:rsi_days].mean(0), down[:rsi_days].mean(0)
    for t in range(rsi_days, n):
        if t > rsi_days:
            au = (au * (rsi_days - 1) + up[t - 1]) / rsi_days
            ad = (ad * (rsi_days - 1) + down[t - 1]) / rsi_days
        rsi[t] = 100.0 - 100.0 / (1.0 + au / np.maximum(ad, 1e-12))
    with np.errstate(invalid="ignore"):
        buy = (close < mean - width * sd) & (rsi < rsi_buy)
        sell = (rsi > rsi_sell) | (close > mean + width * sd)
    return buy, sell


def test(close, buy, sell, first, last, sets):
    """Trade the signals of days first..last-1 at the next close. Per set: trades, daily profit above
    holding after costs, and the same with costs doubled."""
    cols = close.shape[1]
    qty, trades = np.zeros(cols), np.zeros(cols)
    days = last - first
    pnl, cost, open_count = (
        np.zeros((days, cols)),
        np.zeros((days, cols)),
        np.zeros((days, cols)),
    )
    for t in range(first + 1, last + 1):
        i = t - first - 1
        pnl[i] = qty * (close[t] - close[t - 1])
        held = qty > 0
        selling = held & (sell[t - 1] | (t == last))
        buying = ~held & buy[t - 1] & (t < last)
        cost[i] = COST * (qty * close[t] * selling + AMOUNT * buying)
        trades += selling
        qty = np.where(selling, 0.0, np.where(buying, AMOUNT / close[t], qty))
        open_count[i] = qty > 0
    per_set = lambda x: x.reshape(x.shape[0], sets, SHARES).sum(2)
    money = AMOUNT * per_set(open_count).mean(
        0
    )  # the idea's average money in the market, per set
    hold_qty = np.repeat(money / SHARES, SHARES) / close[first]
    hold = per_set(hold_qty * np.diff(close[first : last + 1], axis=0))
    hold_cost = np.zeros_like(hold)
    hold_cost[0], hold_cost[-1] = (
        COST * money,
        COST * per_set((hold_qty * close[last])[None])[0],
    )
    above = per_set(pnl) - per_set(cost) - (hold - hold_cost)
    above2 = per_set(pnl) - 2 * per_set(cost) - (hold - 2 * hold_cost)
    return per_set(trades[None])[0], above, above2


def verdicts(trades, above, above2, limit=0.05):
    from scipy import stats  # only the luck figure needs it

    n = above.shape[0]
    t = above.mean(0) / (above.std(0, ddof=1) / sqrt(n) + 1e-12)
    luck = stats.t.sf(t, n - 1)
    basic = (trades >= 30) & (above.sum(0) > 0) & (above2.sum(0) > 0)
    ok = basic & (luck < limit)
    fail = (trades >= 30) & (above.sum(0) <= 0)
    return ok, fail, basic


def run(kind, sets, seed0, older_stage=True):
    good, tuned = kind == "good", kind == "tuned"
    close = np.concatenate([prices(seed0 + s, good) for s in range(sets)], axis=1)
    best, best_profit = np.zeros(sets, dtype=int), np.full(sets, -np.inf)
    older = {}
    for g, (b, w, r) in enumerate(GRID if tuned else [TEXTBOOK]):
        buy, sell = signals(close[:OLD], b, w, r)
        trades, above, _ = test(close, buy, sell, 30, OLD - 1, sets)
        older[g] = (
            (trades >= 30) & (above.sum(0) > 0)
            if older_stage
            else np.ones(sets, dtype=bool)
        )
        better = above.sum(0) > best_profit
        best, best_profit = (
            np.where(better, g, best),
            np.where(better, above.sum(0), best_profit),
        )
    ok, fail, basic, reached = (np.zeros(sets, dtype=bool) for _ in range(4))
    n_new = np.zeros(sets)
    for g, (b, w, r) in enumerate(GRID if tuned else [TEXTBOOK]):
        mine = (best == g) & older[g]
        if not mine.any():
            continue
        buy, sell = signals(close, b, w, r)
        trades, above, above2 = test(close, buy, sell, OLD, DAYS - 1, sets)
        o, f, bs = verdicts(trades, above, above2)
        ok, fail, basic, reached = (
            ok | (o & mine),
            fail | (f & mine),
            basic | (bs & mine),
            reached | mine,
        )
        n_new = np.where(mine, trades, n_new)
    return reached, ok, fail, basic, n_new


if __name__ == "__main__":
    sets = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    print(f"{sets} invented price sets each; the final test is the newer 565 days")
    print(
        "  idea                        passed older  trades(newer)  no luck rule    PASS    FAIL  not a pass"
    )
    rows = (
        ("worthless", 1000, True),
        ("tuned", 1000, True),
        ("good", 5000, True),
        ("worthless, final test only", 1000, False),
        ("good, final test only", 5000, False),
    )
    for name, seed0, older_stage in rows:
        kind = name.split(",")[0]
        reached, ok, fail, basic, n = [], [], [], [], []
        for chunk in range(0, sets, 100):
            out = run(kind, min(100, sets - chunk), seed0 + chunk, older_stage)
            for acc, x in zip((reached, ok, fail, basic, n), out):
                acc.append(x)
        reached, ok, fail, basic, n = map(np.concatenate, (reached, ok, fail, basic, n))
        mean_n = n[reached].mean() if reached.any() else 0
        print(
            f"  {name:26s}  {reached.sum():12d}  {mean_n:13.0f}  {basic.sum():12d}  {ok.sum():6d}"
            f"  {(fail & reached).sum():6d}  {sets - ok.sum():10d}"
        )
