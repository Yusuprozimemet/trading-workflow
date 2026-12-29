import datetime
import math
import random
from typing import NamedTuple

import numpy as np

SHARES = tuple(f"S{i:02d}" for i in range(1, 21))  # "S01" .. "S20"
FIRST, LAST = datetime.date(2016, 1, 4), datetime.date(2026, 12, 31)
KINDS = ("random", "dip")


class Prices(NamedTuple):
    seed: int
    kind: str  # "random" or "dip"
    days: list[datetime.date]  # 2,869 weekdays, oldest first
    shares: list[str]  # list(SHARES)
    closes: np.ndarray  # float64, shape (len(days), len(shares)), whole cents
    falls: dict[str, list[datetime.date]]  # every share is a key; [] each for "random"


def weekdays(first, last):
    """Every Monday to Friday from first to last, both included."""
    days = []
    day = first
    while day <= last:
        if day.weekday() < 5:
            days.append(day)
        day += datetime.timedelta(days=1)
    return days


def invent(seed, kind):
    """One invented set of prices. The same seed and kind always give the same numbers."""
    if kind not in KINDS:
        raise ValueError(f"kind must be random or dip, not {kind!r}")
    days = weekdays(FIRST, LAST)
    n = len(days)
    blocks = 2 * len(SHARES) + 1  # one market block, then one per share twice over
    raw = (
        random.Random(seed)
        .getrandbits(32 * n * blocks * 4)
        .to_bytes(4 * n * blocks * 4, "little")
    )
    u = np.frombuffer(raw, dtype="<u4").reshape(n, blocks, 4) / 2.0**32
    z = (u.sum(2) - 2.0) * math.sqrt(3.0)
    r = 0.0004 + 0.013 * (
        math.sqrt(0.3) * z[:, :1] + math.sqrt(0.7) * z[:, 1 : len(SHARES) + 1]
    )
    fall = np.zeros(r.shape, dtype=bool)
    if kind == "dip":
        fall = u[:, len(SHARES) + 1 :, 0] < 1 / 60
        r = r - 0.10 * fall
        for k in range(1, 11):
            r[k:] += 0.008 * fall[:-k]
    closes = np.round(100.0 * np.cumprod(1.0 + r, axis=0) * 100.0) / 100.0
    falls = {
        share: [days[t] for t in np.flatnonzero(fall[:, i])]
        for i, share in enumerate(SHARES)
    }
    return Prices(seed, kind, days, list(SHARES), closes, falls)
