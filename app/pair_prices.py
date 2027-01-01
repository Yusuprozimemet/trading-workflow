"""Invented prices of ten pairs, whose gap comes back or does not. No real prices.

The same prices as `checks/pairs_prices.py` makes, built in the app so that the checker of a pairs
idea does not import from `checks/`. The second share of each pair is the one `invent(seed, "random")`
gives; the first is the second times e to the power of the gap, rounded to whole cents.
"""

import math
import random

import numpy as np

from app.prices import SHARES, invent

MOVES = np.tile([0.012, 0.011, 0.005, 0.020, 0.010], 2)
HALVES_IN = 20


def invent_pairs(seed, kind):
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
