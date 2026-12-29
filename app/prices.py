import datetime
import math
import pathlib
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


def save(prices, folder):
    """Write one CSV file per share, and invented.txt saying which seed and kind made them."""
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    # bytes, not text mode: the file ends in "\n" on every system, so the bytes are the same everywhere
    for i, share in enumerate(prices.shares):
        text = "day,close\n" + "".join(
            f"{day.isoformat()},{close:.2f}\n"
            for day, close in zip(prices.days, prices.closes[:, i])
        )
        (folder / f"{share}.csv").write_bytes(text.encode("utf-8"))
    info = f"seed {prices.seed}, {prices.kind}\n"
    (folder / "invented.txt").write_bytes(info.encode("utf-8"))


def _lines(path):
    """The file's lines, header included. A "\r" before the "\n" is not part of the line."""
    text = pathlib.Path(path).read_bytes().decode("utf-8")
    lines = text.split("\n")
    if lines[-1] == "":
        lines.pop()  # the piece after the final "\n", not a line
    return [line.removesuffix("\r") for line in lines]


def check(folder):
    """Problems with the prices in folder, one message each; [] when there are none."""
    path = pathlib.Path(folder)
    if not any(path.glob("*.csv")):  # a folder not there has none
        return [f"{folder}: no prices"]
    return []


def load(folder):
    """Each share's days and closes, from the folder's CSV files, keyed by share name.

    Each share keeps its own days, so a set whose shares have different days still loads.
    """
    problems = check(folder)
    if problems:
        raise ValueError(problems[0])
    loaded = {}
    for path in sorted(pathlib.Path(folder).glob("*.csv"), key=lambda p: p.name):
        days, closes = [], []
        for row in _lines(path)[1:]:
            day, close = row.split(",")
            days.append(datetime.date.fromisoformat(day))
            closes.append(float(close))
        loaded[path.stem] = (days, np.array(closes, dtype=np.float64))
    return loaded
