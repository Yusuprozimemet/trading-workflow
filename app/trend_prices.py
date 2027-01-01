"""Invented prices whose direction turns every 40 days. Invented only, no real prices.

The same movement as `invent(seed, "random")` in `app.prices`, with a drift that turns: each share
gains 0.4% a day for 40 days and loses 0.4% a day for the next 40, starting at its own place in
the 80. The app builds them itself, so it does not import from `checks/`, which holds the trial
that first used them.
"""

import math
import random

import numpy as np

from app.prices import FIRST, LAST, SHARES, Prices, weekdays

DRIFT, STRETCH = 0.004, 40


def invent_trend(seed):
    """One invented set of trending prices. The same seed always gives the same numbers."""
    days = weekdays(FIRST, LAST)
    n, count = len(days), len(SHARES)
    blocks = 2 * count + 1  # one market block, then one per share twice over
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
    return Prices(seed, "trend", days, list(SHARES), closes, {s: [] for s in SHARES})
