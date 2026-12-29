import datetime
import itertools
import math
import pathlib
import random
import re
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


# the two spin-offs plan.md names: a big fall in these months is checked for
SPIN_OFFS = {"T": (2022, 4), "FDX": (2026, 6)}
WEEKEND = ("Saturday", "Sunday")
DATE_TEXT = re.compile(r"\d{4}-\d{2}-\d{2}")


def _day(text):
    """The day a text reads as, or None: YYYY-MM-DD and a real date, nothing else."""
    if not DATE_TEXT.fullmatch(text):
        return None
    try:
        return datetime.date.fromisoformat(text)
    except ValueError:
        return None


def _close(text):
    """The close a text reads as, or None: a number above zero, and not nan nor inf."""
    try:
        close = float(text)
    except ValueError:
        return None
    return close if math.isfinite(close) and close > 0 else None


def _read_share(name, lines):
    """One share's lines read as (its one unreadable line or None, its days, its own problems,
    its good closes). Own problems are (day, message); good closes are (day, close), oldest first.
    """
    header = lines[0] if lines else ""
    if header != "day,close":
        return f'{name}: line 1 reads "{header}"', set(), [], []
    present, own, closes = set(), [], []
    latest = None
    for number, line in enumerate(lines[1:], start=2):
        parts = line.split(",")
        day = _day(parts[0]) if len(parts) == 2 else None
        if day is None:
            return f'{name}: line {number} reads "{line}"', set(), [], []
        text = parts[1]
        # a weekend day is missing from no share, so it is not a day of the set
        if day.weekday() >= 5:
            own.append((day, f"{name}: {day} is a {WEEKEND[day.weekday() - 5]}"))
            continue
        if day in present:
            own.append((day, f"{name}: {day} is there twice"))
            continue
        present.add(day)
        if latest is not None and day < latest:
            own.append((day, f"{name}: {day} comes after {latest}"))
            continue
        latest = day
        close = _close(text)
        if close is None:
            own.append((day, f'{name}: {day} has the close "{text}"'))
        else:
            closes.append((day, close))
    return None, present, own, closes


def _jumps(name, closes):
    """The split and spin-off problems of one share's good closes, each as (day, message)."""
    found = []
    # the limits are on the ratio as it is; only the printed number is rounded
    for (_, before), (day, close) in itertools.pairwise(closes):
        ratio = close / before
        if ratio < 0.6 or ratio > 1.6:
            why = f"closes at {round(ratio * 100)}% of the day before: a split"
        elif SPIN_OFFS.get(name) == (day.year, day.month) and ratio < 0.85:
            why = f"falls {round((1 - ratio) * 100)}%: a spin-off"
        else:
            continue
        found.append((day, f"{name}: {day} {why} that was not corrected?"))
    return found


def check(folder):
    """Problems with the prices in folder, one message each; [] when there are none."""
    files = sorted(pathlib.Path(folder).glob("*.csv"), key=lambda p: p.name)
    read = {path.stem: _read_share(path.stem, _lines(path)) for path in files}
    days = set().union(*(present for _, present, _, _ in read.values()))
    problems = []
    for name, (bad, present, own, closes) in read.items():
        if bad:  # a share with an unreadable line takes part in nothing else
            problems.append(bad)
            continue
        found = own + _jumps(name, closes)
        found += [(day, f"{name}: {day} is missing") for day in sorted(days - present)]
        problems += [message for _, message in sorted(found, key=lambda item: item[0])]
    if not days:  # no .csv, a folder not there, or files that hold no day
        problems.append(f"{folder}: no prices")
    for before, after in itertools.pairwise(sorted(days)):
        if (after - before).days > 4:
            gap = (after - before).days
            problems.append(f"{before} to {after}: no prices for {gap} days")
    return problems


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
