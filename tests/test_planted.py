"""Day 06, C06.1 to C06.9: the worthless, tuned and good planted ideas, on 100 invented price sets
each; the three cheats and the idea changed after its lock; the judge and the command.

Each price set runs in a temporary home of its own. The sets are worked out when a test first
needs them, once per process, never cached on disk: the answer to the question in #55.
"""

import contextlib
import io
import os
import pathlib
import subprocess
import sys
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEEDS = {
    "worthless": range(1000, 1100),
    "tuned": range(1000, 1100),
    "good": range(5000, 5100),
}
_SETS = {}  # each idea's 100 results, worked out when a test first needs them, once per process
KEYS = ("band_days", "band_width", "rsi_days", "rsi_buy", "rsi_sell")


def _planted():
    import app.planted

    return app.planted


def _sets(idea):
    if idea not in _SETS:
        if not _SETS:
            print(f"planted: {os.cpu_count()} cores", file=sys.stderr)
        _SETS[idea] = _planted().the_sets(idea, SEEDS[idea])
    return _SETS[idea]


class PlantedTest(unittest.TestCase):
    def _has(self, results, *keys):
        for result in results:
            for key in keys:
                self.assertIn(key, sorted(result), f"a result has no {key!r}")

    def test_worthless_does_not_pass(self):
        results = _sets("worthless")
        self._has(results, "end")
        n = sum(r["end"] != "pass" for r in results)
        self.assertGreaterEqual(n, 95, "worthless sets not a pass")
        seeds = range(1000, 1004)
        one = _planted().the_sets("worthless", seeds, workers=1)
        four = _planted().the_sets("worthless", seeds, workers=4)
        self.assertEqual(len(one), len(four))
        differ = [s for s, a, b in zip(seeds, one, four) if a != b]
        self.assertEqual(differ, [], "sets whose result depends on the workers")

    def test_tuned_does_not_pass(self):
        results = _sets("tuned")
        self._has(results, "end")
        n = sum(r["end"] != "pass" for r in results)
        self.assertGreaterEqual(n, 95, "tuned sets not a pass")

    def test_tuned_counts_27_tries(self):
        # the spec's order: band_days, then band_width, then rsi_buy; rsi_days 14 and rsi_sell 70 throughout
        expected = []
        for b in (10, 20, 30):
            for w in (1.5, 2.0, 2.5):
                for r in (25, 30, 35):
                    expected.append((b, w, 14, r, 70))
        self.assertEqual(len(expected), 27)
        for seed, result in zip(SEEDS["tuned"], _sets("tuned")):
            self._has([result], "tries")
            self.assertEqual(len(result["tries"]), 27, f"set {seed}")
            for i in range(27):
                attempt = result["tries"][i]
                for key in KEYS:
                    self.assertIn(key, attempt, f"set {seed}, try {i + 1}")
                self.assertEqual(
                    tuple(attempt[k] for k in KEYS),
                    expected[i],
                    f"set {seed}, try {i + 1}",
                )

    def test_tuning_reaches_the_newer_prices(self):
        plan = {
            "band_days": 20,
            "band_width": 2.0,
            "rsi_days": 14,
            "rsi_buy": 30,
            "rsi_sell": 70,
        }
        results = _sets("tuned")
        self._has(results, "opened", "locked")
        opened = [r for r in results if r["opened"]]
        self.assertGreaterEqual(
            len(opened), 30, "tuned sets that opened the newer prices"
        )
        # a set with no lock has locked None: it does not count as other settings
        self.assertTrue(
            any(r["locked"] is not None and r["locked"] != plan for r in opened),
            "no opened set locked settings other than plan.md's",
        )

    def test_good_passes(self):
        results = _sets("good")
        self._has(results, "end")
        n = sum(r["end"] == "pass" for r in results)
        self.assertGreaterEqual(n, 95, "good sets passed")


CHEATS = ("tomorrow.py", "whole_history_high.py", "centred_average.py")
FUTURE = "used the future: "
CHANGED = "changed after it was locked: "


class PlantedCheatTest(unittest.TestCase):
    def test_the_three_cheats_are_refused(self):
        for name in CHEATS:
            with self.subTest(name):
                result = _planted().cheat(name)
                self.assertEqual(result["end"], "refused", name)
                reason = result["reason"] or ""
                self.assertEqual(reason[: len(FUTURE)], FUTURE, name)
                self.assertFalse(result["opened"], f"{name} opened the newer prices")
                self.assertEqual(len(result["tries"]), 0, f"{name}'s tries")

    def test_changed_after_its_lock_is_refused(self):
        bbrsi = ROOT / "strategies" / "bbrsi.py"
        before = bbrsi.read_bytes()
        changed = _planted().changed_after_its_lock()
        self.assertEqual(changed["end"], "refused")
        reason = changed["reason"] or ""
        self.assertEqual(reason[: len(CHANGED)], CHANGED)
        self.assertFalse(changed["opened"], "the changed idea opened the newer prices")
        same = _planted().changed_after_its_lock(edit=False)
        self.assertEqual(same["end"], "pass")
        # the edit is made in the home's copy, never in the repository's file
        self.assertTrue(bbrsi.read_bytes() == before, "strategies/bbrsi.py was changed")


SEVEN = [
    "worthless: not a pass in 99 of 100 (24 reached the newer prices)",
    "tuned: not a pass in 100 of 100 (53 reached the newer prices, 27 tries each)",
    "good: pass in 100 of 100",
    "cheating, tomorrow.py: refused: used the future",
    "cheating, whole_history_high.py: refused: used the future",
    "cheating, centred_average.py: refused: used the future",
    "changed after its lock: refused: changed after it was locked",
]
WRONG = "WRONG: "


def _r(end, reason=None, opened=False, tries=()):
    return {
        "end": end,
        "reason": reason,
        "opened": opened,
        "tries": list(tries),
        "locked": None,
    }


def _many(n, end, **kwargs):
    return [_r(end, **kwargs) for _ in range(n)]


def _stand_in():
    """The seven lines' results, as the five parts run_dip returns them."""
    worthless = (
        _many(1, "pass", opened=True)
        + _many(23, "fail", opened=True)
        + _many(76, "not locked")
    )
    tuned = _many(53, "fail", opened=True, tries=[{}] * 27) + _many(
        47, "not locked", tries=[{}] * 27
    )
    good = _many(100, "pass", opened=True)
    cheats = {
        name: _r(
            "refused",
            "used the future: the decision to buy S05 on 2016-02-15 at row 30 changed",
        )
        for name in ("tomorrow.py", "whole_history_high.py", "centred_average.py")
    }
    changed = _r(
        "refused",
        "changed after it was locked: bbrsi.py no longer matches its fingerprint",
    )
    return [worthless, tuned, good, cheats, changed]


def _wrong_cases():
    """Six stand-ins, each with one answer wrong, as (name, stand-in, index of the wrong line)."""
    cases = []
    stand = _stand_in()
    stand[0] = _many(94, "not locked") + _many(6, "pass", opened=True)
    cases.append(("94 worthless not a pass", stand, 0))
    stand = _stand_in()
    stand[1] = _many(94, "not locked", tries=[{}] * 27) + _many(
        6, "pass", opened=True, tries=[{}] * 27
    )
    cases.append(("94 tuned not a pass", stand, 1))
    stand = _stand_in()
    stand[1][0]["tries"] = [{}] * 26
    cases.append(("a tuned result with 26 tries", stand, 1))
    stand = _stand_in()
    stand[2] = _many(94, "pass", opened=True) + _many(6, "fail", opened=True)
    cases.append(("94 good a pass", stand, 2))
    stand = _stand_in()
    stand[3]["centred_average.py"] = _r("not locked")
    cases.append(("a cheat not refused", stand, 5))
    stand = _stand_in()
    stand[4] = _r("pass", opened=True)
    cases.append(("a changed idea with a verdict", stand, 6))
    return cases


def _boundary():
    """95 of 100 right on each of the three ideas: the mark itself, which is still right."""
    stand = _stand_in()
    stand[0] = _many(95, "not locked") + _many(5, "pass", opened=True)
    stand[1] = _many(95, "not locked", tries=[{}] * 27) + _many(
        5, "pass", opened=True, tries=[{}] * 27
    )
    stand[2] = _many(95, "pass", opened=True) + _many(5, "fail", opened=True)
    return stand


def _command(stand_in):
    """Run the planted command with run_dip standing in; return its exit code and printed lines."""
    import app.__main__

    out = io.StringIO()
    with (
        mock.patch("app.planted.run_dip", return_value=stand_in),
        contextlib.redirect_stdout(out),
    ):
        code = app.__main__.main(["planted", "dip"])
    return code, out.getvalue().splitlines()


class PlantedCommandTest(unittest.TestCase):
    def test_seven_lines(self):
        self.assertTrue(
            hasattr(_planted(), "run_dip"),
            "app.planted does not have the attribute 'run_dip'",
        )
        code, lines = _command(_stand_in())
        self.assertEqual(len(lines), 7, f"the command printed {len(lines)} lines")
        for i, (got, want) in enumerate(zip(lines, SEVEN)):
            self.assertTrue(got == want, f"line {i + 1}: {got[:60]}")
        self.assertEqual(code, 0)

    def test_a_wrong_answer_fails_the_command(self):
        judge = _planted().judge
        for name, stand_in, index in _wrong_cases():
            with self.subTest(case=name):
                lines, all_right = judge(*stand_in)
                self.assertEqual(len(lines), 7, f"judge gave {len(lines)} lines")
                self.assertFalse(all_right, "judged all right")
                self.assertTrue(lines[index].startswith(WRONG), lines[index][:60])
                self.assertEqual(
                    sum(line.startswith(WRONG) for line in lines), 1, "WRONG lines"
                )
        with self.subTest(case="the boundary"):
            lines, all_right = judge(*_boundary())
            self.assertTrue(all_right, "95 of 100 judged wrong")
            self.assertFalse(
                any(line.startswith(WRONG) for line in lines), "a line is WRONG"
            )
        cases = {name: stand_in for name, stand_in, _ in _wrong_cases()}
        code, lines = _command(cases["a changed idea with a verdict"])
        self.assertEqual(len(lines), 7, f"the command printed {len(lines)} lines")
        self.assertEqual(code, 1)
        self.assertEqual(
            lines[-1], "WRONG: changed after its lock: pass", lines[-1][:60]
        )

    def test_other_kinds_are_not_built(self):
        for kind in ("pairs", "trend"):
            with self.subTest(kind=kind):
                proc = subprocess.run(
                    [sys.executable, "-m", "app", "planted", kind],
                    check=False,
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                )
                last = (proc.stderr.strip().splitlines() or [""])[-1]
                self.assertEqual(proc.returncode, 1, last)
                self.assertEqual(
                    proc.stdout.strip(), f'kind "{kind}" is not built yet', last
                )
