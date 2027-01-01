"""The planted ideas: invented ideas whose right answer is known, each run the whole way of Day 5 in a temporary home of its own.

Each set of invented prices gets a home made in the system's temporary folder and removed after its
run, so no idea sees another's record or prices. Standard library and numpy only.
"""

import datetime
import decimal
import json
import multiprocessing
import os
import pathlib
import shutil
import tempfile

import app.prices
import app.strategy
from app import ideas, record

ROOT = pathlib.Path(__file__).resolve().parent.parent
BBRSI = ROOT / "strategies" / "bbrsi.py"
PLANTED = ROOT / "planted"
# plan.md's settings, the same as strategies/bbrsi.py's SETTINGS
PLAN = {
    "band_days": 20,
    "band_width": 2.0,
    "rsi_days": 14,
    "rsi_buy": 30,
    "rsi_sell": 70,
}
PRICES = {"worthless": "random", "tuned": "random", "good": "dip"}
# the 27 tries, in the order the spec gives: band_days, then band_width, then rsi_buy
TUNED = [
    {"band_days": b, "band_width": w, "rsi_buy": r}
    for b in (10, 20, 30)
    for w in (1.5, 2.0, 2.5)
    for r in (25, 30, 35)
]
RULES = {
    "dip": "buy below the lower band on a low RSI; sell on a high RSI or above the upper band",
    "pairs": "buy the cheap share of each pair and sell the dear one short; close both when the gap is back at its average",
    "trend": "buy when the MACD line crosses above its signal line; sell when it crosses below",
}
TODAY = datetime.date(2026, 12, 30)
NAME = "planted"
SEEDS = {
    "worthless": range(1000, 1100),
    "tuned": range(1000, 1100),
    "good": range(5000, 5100),
}
CHEATS = ("tomorrow.py", "whole_history_high.py", "centred_average.py")
MARK = 95  # of 100 sets: plan.md's "at least 95 of 100"


def one_set(idea, seed):
    """Run one planted idea on one set of invented prices, in a home of its own; return its result."""
    if idea not in PRICES:
        raise ValueError(f"no planted idea {idea!r}")
    prices = app.prices.invent(seed, PRICES[idea])
    tries = TUNED if idea == "tuned" else [None]
    home = tempfile.mkdtemp(prefix="planted-")
    try:
        card_path = _card(home)
        return _walk(home, card_path, prices, tries)
    finally:
        shutil.rmtree(home)


def _card(home, strategy=BBRSI, settings=None, kind="dip"):
    """Write the planted card at the home's top, where ideas/ does not look; return its path."""
    card = {
        "name": NAME,
        "kind": kind,
        "rule": RULES[kind],
        "reason": "a planted idea whose right answer is known",
        "strategy": str(strategy),
        "settings": dict(PLAN if settings is None else settings),
        "shares": list(app.prices.SHARES),
    }
    path = pathlib.Path(home, "card.json")
    path.write_bytes(json.dumps(card, indent=2).encode("utf8"))
    return path


def _walk(home, card_path, prices, tries, before_final=None, measure="above_holding"):
    """The whole way of Day 5: propose, approve, try, lock the best try, then the final test."""
    ideas.propose(home, card_path, TODAY)
    ideas.approve(home, NAME, TODAY)
    try:
        for settings in tries:
            ideas.try_older(home, NAME, prices, TODAY, settings)
        best = _best(home, measure)
        if best is not None:
            ideas.lock(home, NAME, prices, TODAY, try_number=best["try_number"])
            if before_final is not None:
                before_final()
            ideas.final(home, NAME, prices, TODAY)
    except ValueError:
        # a refusal is a result; any other error is a bug and must not look like one
        if not _refused_last(home):
            raise
    return _result(home)


def _best(home, measure="above_holding"):
    """The try with the highest profit (above holding for dip, the test's own for pairs), the first of equal ones, if it was good enough.

    The best try is chosen among all the tries, as the spec's trial does; a best try that failed is
    not locked, even when a less profitable one was good enough.
    """
    best = None
    for line in _mine(home):
        if line["event"] != "try":
            continue
        profit = decimal.Decimal(line[measure])
        if best is None or profit > decimal.Decimal(best[measure]):
            best = line
    if best is None or best["outcome"] != "good enough":
        return None
    return best


def _refused_last(home):
    lines = _mine(home)
    return bool(lines) and lines[-1]["event"] == "refused"


def _mine(home):
    return [line for line in record.read(home) if line["idea"] == NAME]


def _result(home):
    """The idea's end, reason, opened, tries and locked settings, read from its record."""
    lines = _mine(home)
    refused = [line for line in lines if line["event"] == "refused"]
    verdicts = [line for line in lines if line["event"] == "verdict"]
    locked = [line for line in lines if line["event"] == "locked"]
    if verdicts:
        end = verdicts[-1]["verdict"]
    elif refused:
        end = "refused"
    else:
        end = "not locked"
    return {
        "end": end,
        "reason": refused[-1]["reason"] if refused else None,
        "opened": any(line["event"] == "opened" for line in lines),
        "tries": [line["settings"] for line in lines if line["event"] == "try"],
        "locked": locked[-1]["settings"] if locked else None,
    }


def the_sets(idea, seeds, workers=None, one=None):
    """The results of the seeds, in the seeds' order, run in worker processes started as Windows starts them."""
    one = one_set if one is None else one
    workers = os.cpu_count() if workers is None else workers
    with multiprocessing.get_context("spawn").Pool(workers) as pool:
        return pool.starmap(one, [(idea, seed) for seed in seeds], chunksize=1)


def cheat(file_name):
    """Run one cheating strategy from planted/ on invented prices, as an honest idea is run."""
    strategy = PLANTED / file_name
    settings = app.strategy.load(strategy).settings
    prices = app.prices.invent(1000, "random")
    home = tempfile.mkdtemp(prefix="planted-")
    try:
        card_path = _card(home, strategy, settings)
        return _walk(home, card_path, prices, [None])
    finally:
        shutil.rmtree(home)


def changed_after_its_lock(edit=True):
    """Lock the good idea on a copy of bbrsi.py, and edit the copy before its final test when edit is True."""
    prices = app.prices.invent(5000, "dip")
    home = tempfile.mkdtemp(prefix="planted-")
    try:
        copy = pathlib.Path(home, "bbrsi.py")
        shutil.copyfile(BBRSI, copy)
        card_path = _card(home, copy)
        before_final = (lambda: _edit_rsi_buy(copy)) if edit else None
        return _walk(home, card_path, prices, [None], before_final)
    finally:
        shutil.rmtree(home)


def _edit_rsi_buy(path):
    """Change rsi_buy from 30 to 31 in the copy's bytes, so that its fingerprint no longer matches."""
    text = path.read_bytes()
    if text.count(b'"rsi_buy": 30,') != 1:
        raise ValueError("rsi_buy is not written once in the copy")
    path.write_bytes(text.replace(b'"rsi_buy": 30,', b'"rsi_buy": 31,'))


def run_dip(workers=None):
    """Run the 300 sets and five more: the slowest thing in the app, about 19 minutes of one core."""
    worthless = the_sets("worthless", SEEDS["worthless"], workers)
    tuned = the_sets("tuned", SEEDS["tuned"], workers)
    good = the_sets("good", SEEDS["good"], workers)
    cheats = {name: cheat(name) for name in CHEATS}
    return worthless, tuned, good, cheats, changed_after_its_lock()


def judge(worthless, tuned, good, cheats, changed):
    """One line per planted idea, each cheat and the changed idea; a line is WRONG when its answer is."""
    return judged(worthless, tuned, good, cheats, changed, CHEATS, len(TUNED))


def judged(worthless, tuned, good, cheats, changed, names, tries):
    """The judge of any kind: `names` are its cheats, and each tuned set must have `tries` tries."""
    answers = []
    n = _not_passes(worthless)
    opened = sum(result["opened"] for result in worthless)
    answers.append(
        (
            f"worthless: not a pass in {n} of {len(worthless)} ({opened} reached the newer prices)",
            n >= MARK,
        )
    )
    n = _not_passes(tuned)
    opened = sum(result["opened"] for result in tuned)
    counts = sorted({len(result["tries"]) for result in tuned})
    each = (
        f"{counts[0]} tries each"
        if len(counts) == 1
        else f"{counts[0]} to {counts[-1]} tries"
    )
    answers.append(
        (
            f"tuned: not a pass in {n} of {len(tuned)} ({opened} reached the newer prices, {each})",
            n >= MARK and counts == [tries],
        )
    )
    n = sum(result["end"] == "pass" for result in good)
    answers.append((f"good: pass in {n} of {len(good)}", n >= MARK))
    for name in names:
        result = cheats[name]
        right = result["end"] == "refused" and result["reason"].startswith(
            "used the future: "
        )
        answers.append((f"cheating, {name}: {_shown(result)}", right))
    right = changed["end"] == "refused" and changed["reason"].startswith(
        "changed after it was locked: "
    )
    answers.append((f"changed after its lock: {_shown(changed)}", right))
    lines = [text if right else f"WRONG: {text}" for text, right in answers]
    return lines, all(right for _, right in answers)


def _not_passes(results):
    return sum(result["end"] != "pass" for result in results)


def _shown(result):
    """The end of a result; for a refusal, its reason up to the first colon, so no path is printed."""
    if result["end"] != "refused":
        return result["end"]
    return "refused: " + result["reason"].split(": ", 1)[0]
