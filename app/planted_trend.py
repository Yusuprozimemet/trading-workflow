"""Day 12's planted trend ideas, run the whole way of Day 5 with app/planted.py's walk and judge.

Each set of invented prices gets a home made in the system's temporary folder and removed after its
run, so no idea sees another's record or prices. Standard library and numpy only.
"""

import pathlib
import shutil
import tempfile

import app.prices
import app.strategy
from app import planted
from app.trend_prices import invent_trend

MACD = planted.ROOT / "strategies" / "macd.py"
SETTINGS = {"fast": 12, "slow": 26, "signal": 9}  # the same as strategies/macd.py's
TUNED = [
    {"fast": f, "slow": s, "signal": g}
    for f in (8, 12, 16)
    for s in (20, 26, 32)
    for g in (6, 9, 12)
]
CHEATS = ("macd_a_day_early.py", "macd_whole_history.py", "trend_tomorrow.py")
SEEDS = planted.SEEDS


def _prices(idea, seed):
    """The invented prices of one set: trend ones for good, the random walk for the two that must not pass."""
    if idea == "good":
        return invent_trend(seed)
    if idea in ("worthless", "tuned"):
        return app.prices.invent(seed, "random")
    raise ValueError(f"no planted trend idea {idea!r}")


def one_set(idea, seed):
    """Run one planted trend idea on one set of invented prices, in a home of its own; return its result."""
    prices = _prices(idea, seed)
    tries = TUNED if idea == "tuned" else [None]
    home = tempfile.mkdtemp(prefix="planted-")
    try:
        card_path = planted._card(home, MACD, SETTINGS, kind="trend")
        return planted._walk(home, card_path, prices, tries)
    finally:
        shutil.rmtree(home)


def the_sets(idea, seeds, workers=None):
    """The results of the seeds, as the planted dip's are worked out."""
    return planted.the_sets(idea, seeds, workers, one=one_set)


def cheat(file_name):
    """Run one cheating trend strategy from planted/ on invented prices, as an honest idea is run."""
    strategy = planted.PLANTED / file_name
    settings = app.strategy.load(strategy).settings
    prices = app.prices.invent(1, "random")
    home = tempfile.mkdtemp(prefix="planted-")
    try:
        card_path = planted._card(home, strategy, settings, kind="trend")
        return planted._walk(home, card_path, prices, [None])
    finally:
        shutil.rmtree(home)


def changed_after_its_lock(edit=True):
    """Lock the good idea on a copy of macd.py, and edit the copy before its final test when edit is True."""
    prices = invent_trend(5000)
    home = tempfile.mkdtemp(prefix="planted-")
    try:
        copy = pathlib.Path(home, "macd.py")
        shutil.copyfile(MACD, copy)
        card_path = planted._card(home, copy, SETTINGS, kind="trend")
        before_final = (lambda: _edit_fast(copy)) if edit else None
        return planted._walk(home, card_path, prices, [None], before_final)
    finally:
        shutil.rmtree(home)


def _edit_fast(path):
    """Change fast from 12 to 13 in the copy's bytes, so that its fingerprint no longer matches."""
    text = path.read_bytes()
    if text.count(b'"fast": 12,') != 1:
        raise ValueError("fast is not written once in the copy")
    path.write_bytes(text.replace(b'"fast": 12,', b'"fast": 13,'))


def run_trend(workers=None):
    """Run the 300 sets and the three cheats and the changed idea: the five parts the judge reads."""
    worthless = the_sets("worthless", SEEDS["worthless"], workers)
    tuned = the_sets("tuned", SEEDS["tuned"], workers)
    good = the_sets("good", SEEDS["good"], workers)
    cheats = {name: cheat(name) for name in CHEATS}
    return worthless, tuned, good, cheats, changed_after_its_lock()


def judge(worthless, tuned, good, cheats, changed):
    """One line per planted trend idea, each cheat and the changed idea; a line is WRONG when its answer is."""
    return planted.judged(worthless, tuned, good, cheats, changed, CHEATS, len(TUNED))
