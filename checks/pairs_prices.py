"""Invented prices for a pairs idea: ten pairs whose gap comes back, or does not. No real prices.

Written with the specs of Days 9 to 13 (2026-12-31), before any code of the pairs checker. Day 11
builds these prices again in the app and compares them with `prices()` here.

    python -m checks.pairs_prices

The second share of each pair is the one `invent(seed, "random")` gives. The first is the second
times e to the power of the gap. The gap of a day is the gap of the day before, kept whole
(`random`: it wanders off) or shrunk so that it halves in 20 days (`good`), plus that day's
movement: 1.2%, 1.1%, 0.5%, 2.0% and 1.0% a day for the five pairs, twice over, the sizes
`checks/pass_mark.py` assumed. The movement comes from the blocks of the seed's numbers that
`random` leaves unused.
"""

import math
import random

import numpy as np

from app.prices import SHARES, invent

MOVES = np.tile([0.012, 0.011, 0.005, 0.020, 0.010], 2)
HALVES_IN = 20


def prices(seed, kind):
    """The set `invent(seed, "random")` gives, with the first share of each pair made from the second."""
    if kind not in ("random", "good"):
        raise ValueError(f"kind must be random or good, not {kind!r}")
    base = invent(seed, "random")
    n, blocks = len(base.days), 2 * len(SHARES) + 1
    raw = (
        random.Random(seed)
        .getrandbits(32 * n * blocks * 4)
        .to_bytes(4 * n * blocks * 4, "little")
    )
    u = np.frombuffer(raw, dtype="<u4").reshape(n, blocks, 4) / 2.0**32
    z = (u.sum(2) - 2.0) * math.sqrt(3.0)
    kept = 0.5 ** (1.0 / HALVES_IN) if kind == "good" else 1.0
    gap = np.zeros((n, len(MOVES)))
    so_far = np.zeros(len(MOVES))
    for t in range(n):
        so_far = so_far * kept + MOVES * z[t, len(SHARES) + 1 : len(SHARES) + 11]
        gap[t] = so_far
    closes = base.closes.copy()
    closes[:, 0::2] = np.round(closes[:, 1::2] * np.exp(gap) * 100.0) / 100.0
    return base._replace(kind=kind, closes=closes)


def half_life(closes):
    """In how many days the gaps of the ten pairs halve, worked out from the prices; None if they do not."""
    gap = np.log(closes[:, 0::2]) - np.log(closes[:, 1::2])
    before, change = gap[:-1], np.diff(gap, axis=0)
    slope = (before * change).sum() / (before * before).sum()
    if slope >= 0:
        return None
    return -math.log(2.0) / math.log(1.0 + slope)


if __name__ == "__main__":
    for kind in ("good", "random"):
        found = [half_life(prices(seed, kind).closes) for seed in range(1, 6)]
        shown = ", ".join("none" if days is None else f"{days:.1f}" for days in found)
        print(f"{kind}: the gaps halve in {shown} days (seeds 1 to 5)")
