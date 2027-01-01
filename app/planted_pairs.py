"""Day 11's planted pairs ideas, run the whole way of Day 5 with app/planted.py's walk and judge.

Each set of invented pairs gets a home made in the system's temporary folder and removed after its
run, so no idea sees another's record or prices. Standard library and numpy only.
"""

import pathlib
import shutil
import tempfile

import app.strategy
from app import planted
from app.pair_prices import invent_pairs

PAIRS = planted.ROOT / "strategies" / "pairs.py"
SETTINGS = {"days": 60, "wide": 2.0}  # the same as strategies/pairs.py's
PRICES = {"worthless": "random", "tuned": "random", "good": "good"}
TUNED = [{"days": d, "wide": w} for d in (30, 60, 90) for w in (1.5, 2.0, 2.5)]
CHEATS = ("pairs_whole_history.py", "pairs_ahead.py", "pairs_ratio_of_means.py")
SEEDS = planted.SEEDS


def one_set(idea, seed):
    """Run one planted pairs idea on one set of invented pairs, in a home of its own; return its result."""
    if idea not in PRICES:
        raise ValueError(f"no planted pairs idea {idea!r}")
    prices = invent_pairs(seed, PRICES[idea])
    tries = TUNED if idea == "tuned" else [None]
    home = tempfile.mkdtemp(prefix="planted-")
    try:
        card_path = planted._card(home, PAIRS, SETTINGS, kind="pairs")
        return planted._walk(home, card_path, prices, tries, measure="profit")
    finally:
        shutil.rmtree(home)


def the_sets(idea, seeds, workers=None):
    """The results of the seeds, as the planted dip's are worked out."""
    return planted.the_sets(idea, seeds, workers, one=one_set)


def cheat(file_name):
    """Run one cheating pairs strategy from planted/ on invented pairs, as an honest idea is run."""
    strategy = planted.PLANTED / file_name
    settings = app.strategy.load(strategy).settings
    prices = invent_pairs(1, "random")
    home = tempfile.mkdtemp(prefix="planted-")
    try:
        card_path = planted._card(home, strategy, settings, kind="pairs")
        return planted._walk(home, card_path, prices, [None], measure="profit")
    finally:
        shutil.rmtree(home)


def changed_after_its_lock(edit=True):
    """Lock the good idea on a copy of pairs.py, and edit the copy before its final test when edit is True."""
    prices = invent_pairs(5000, "good")
    home = tempfile.mkdtemp(prefix="planted-")
    try:
        copy = pathlib.Path(home, "pairs.py")
        shutil.copyfile(PAIRS, copy)
        card_path = planted._card(home, copy, SETTINGS, kind="pairs")
        before_final = (lambda: _edit_days(copy)) if edit else None
        return planted._walk(
            home, card_path, prices, [None], before_final, measure="profit"
        )
    finally:
        shutil.rmtree(home)


def _edit_days(path):
    """Change days from 60 to 61 in the copy's bytes, so that its fingerprint no longer matches."""
    text = path.read_bytes()
    if text.count(b'"days": 60,') != 1:
        raise ValueError("days is not written once in the copy")
    path.write_bytes(text.replace(b'"days": 60,', b'"days": 61,'))


def run_pairs(workers=None):
    """Run the 300 sets and the three cheats and the changed idea: the five parts the judge reads."""
    worthless = the_sets("worthless", SEEDS["worthless"], workers)
    tuned = the_sets("tuned", SEEDS["tuned"], workers)
    good = the_sets("good", SEEDS["good"], workers)
    cheats = {name: cheat(name) for name in CHEATS}
    return worthless, tuned, good, cheats, changed_after_its_lock()


def judge(worthless, tuned, good, cheats, changed):
    """One line per planted pairs idea, each cheat and the changed idea; a line is WRONG when its answer is."""
    return planted.judged(worthless, tuned, good, cheats, changed, CHEATS, len(TUNED))
