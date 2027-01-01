"""Day 12's planted trend ideas and the pass mark tried for trend.

C12.8: the pass mark of dip, tried on invented trend prices with the app's own MACD. C12.9 to C12.11:
the worthless, tuned and good trend ideas on 100 invented price sets each; the three trend cheats and
the trend idea changed after its lock; the judge and the command. Each price set runs in a temporary
home of its own, and the sets are worked out once per process, never cached on disk.
"""

import contextlib
import io
import os
import pathlib
import sys
import unittest
from unittest import mock

from tests import test_verdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEEDS = {
    "worthless": range(1000, 1100),
    "tuned": range(1000, 1100),
    "good": range(5000, 5100),
}
_SETS = {}  # each idea's 100 results, worked out when a test first needs them, once per process
TUNED_TRIES = [
    {"fast": f, "slow": s, "signal": g}
    for f in (8, 12, 16)
    for s in (20, 26, 32)
    for g in (6, 9, 12)
]


def _trend():
    import app.planted_trend

    return app.planted_trend


def _sets(idea):
    if idea not in _SETS:
        if not _SETS:
            print(f"planted trend: {os.cpu_count()} cores", file=sys.stderr)
        _SETS[idea] = _trend().the_sets(idea, SEEDS[idea])
    return _SETS[idea]


class TryPassMarkTrendTest(unittest.TestCase):
    """C12.8: the pass mark of dip, tried on invented trend prices; one run of 200 sets."""

    lines = test_verdict.TryPassMarkTest.lines

    def test_the_pass_mark_holds_for_trend(self):
        done = test_verdict._run_trial(kind="trend")
        if "invalid choice: 'trend'" in done.stderr:
            self.fail("try-pass-mark knows dip and pairs only: it exits 2 on trend")
        found = self.lines(done)
        for name, (passed, failed, not_enough, _) in found.items():
            with self.subTest(line=name):
                self.assertEqual(passed + failed + not_enough, 100)
        self.assertLessEqual(found["worthless"][0], 5)
        self.assertGreaterEqual(found["good"][0], 95)
        self.assertGreaterEqual(found["good"][3], 30)
        self.assertEqual(done.returncode, 0)


class PlantedTrendTest(unittest.TestCase):
    def _has(self, results, *keys):
        for result in results:
            for key in keys:
                self.assertIn(key, sorted(result), f"a result has no {key!r}")

    def test_worthless_does_not_pass(self):
        results = _sets("worthless")
        self._has(results, "end")
        n = sum(r["end"] != "pass" for r in results)
        self.assertGreaterEqual(n, 95, "worthless sets not a pass")

    def test_tuned_does_not_pass(self):
        results = _sets("tuned")
        self._has(results, "end", "tries")
        n = sum(r["end"] != "pass" for r in results)
        self.assertGreaterEqual(n, 95, "tuned sets not a pass")
        for i, (seed, result) in enumerate(zip(SEEDS["tuned"], results)):
            self.assertTrue(
                result["tries"] == TUNED_TRIES,
                f"set {seed} (index {i}) does not have the 27 tries",
            )

    def test_tuning_reaches_the_newer_prices(self):
        results = _sets("tuned")
        self._has(results, "opened", "locked")
        opened = [result for result in results if result["opened"]]
        self.assertGreaterEqual(len(opened), 1, "no tuned set reached the newer prices")
        for i, result in enumerate(opened):
            self.assertIsNotNone(result["locked"], f"opened set {i} has no locked try")

    def test_good_passes(self):
        results = _sets("good")
        self._has(results, "end")
        n = sum(r["end"] == "pass" for r in results)
        self.assertGreaterEqual(n, 95, "good sets passed")

    def test_the_three_cheats_are_refused(self):
        for name in CHEATS:
            with self.subTest(name):
                result = _trend().cheat(name)
                self.assertEqual(result["end"], "refused", name)
                reason = result["reason"] or ""
                self.assertTrue(
                    reason.startswith("used the future: the decision to "), name
                )
                self.assertFalse(result["opened"], f"{name} opened the newer prices")
                self.assertEqual(len(result["tries"]), 0, f"{name}'s tries")

    def test_changed_after_its_lock_is_refused(self):
        macd = ROOT / "strategies" / "macd.py"
        before = macd.read_bytes()
        changed = _trend().changed_after_its_lock()
        self.assertEqual(changed["end"], "refused")
        reason = changed["reason"] or ""
        self.assertTrue(reason.startswith("changed after it was locked: "), reason[:60])
        self.assertFalse(changed["opened"], "the changed idea opened the newer prices")
        same = _trend().changed_after_its_lock(edit=False)
        self.assertEqual(same["end"], "pass")
        # the edit is made in the home's copy, never in the repository's file
        self.assertTrue(macd.read_bytes() == before, "strategies/macd.py was changed")


SEVEN = [
    "worthless: not a pass in 100 of 100 (2 reached the newer prices)",
    "tuned: not a pass in 100 of 100 (7 reached the newer prices, 27 tries each)",
    "good: pass in 100 of 100",
    "cheating, macd_a_day_early.py: refused: used the future",
    "cheating, macd_whole_history.py: refused: used the future",
    "cheating, trend_tomorrow.py: refused: used the future",
    "changed after its lock: refused: changed after it was locked",
]
WRONG = "WRONG: "
CHEATS = ("macd_a_day_early.py", "macd_whole_history.py", "trend_tomorrow.py")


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
    """The seven lines' results, as the five parts run_trend returns them.

    Its numbers are those of a real run on the invented prices: 2 worthless sets and 7 tuned ones
    reached the newer prices, and every cheat and the changed idea were refused.
    """
    worthless = _many(2, "fail", opened=True) + _many(98, "not locked")
    tuned = _many(7, "fail", opened=True, tries=[{}] * 27) + _many(
        93, "not locked", tries=[{}] * 27
    )
    good = _many(100, "pass", opened=True)
    cheats = {
        name: _r(
            "refused",
            "used the future: the decision to buy S01 on 2016-02-15 changes when later prices are doubled",
        )
        for name in CHEATS
    }
    changed = _r(
        "refused",
        "changed after it was locked: macd.py is not the file that was locked",
    )
    return [worthless, tuned, good, cheats, changed]


def _wrong_cases():
    """Eight stand-ins, each with one answer wrong, as (name, stand-in, index of the wrong line)."""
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
    stand[3]["macd_a_day_early.py"] = _r("not locked")
    cases.append(("a cheat not refused", stand, 3))
    stand = _stand_in()
    stand[3]["macd_whole_history.py"] = _r("not locked")
    cases.append(("a second cheat not refused", stand, 4))
    stand = _stand_in()
    stand[3]["trend_tomorrow.py"] = _r("not locked")
    cases.append(("a third cheat not refused", stand, 5))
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
    """Run the planted trend command with run_trend standing in; return its exit code and printed lines."""
    import app.__main__

    out = io.StringIO()
    with (
        mock.patch("app.planted_trend.run_trend", return_value=stand_in),
        contextlib.redirect_stdout(out),
    ):
        code = app.__main__.main(["planted", "trend"])
    return code, out.getvalue().splitlines()


class PlantedTrendCommandTest(unittest.TestCase):
    def test_seven_lines(self):
        code, lines = _command(_stand_in())
        self.assertEqual(len(lines), 7, f"the command printed {len(lines)} lines")
        for i, (got, want) in enumerate(zip(lines, SEVEN)):
            self.assertTrue(got == want, f"line {i + 1}: {got[:60]}")
        self.assertEqual(code, 0)

    def test_a_wrong_answer_fails_the_command(self):
        judge = _trend().judge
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
        for name, stand_in, index in _wrong_cases():
            with self.subTest(command=name):
                code, lines = _command(stand_in)
                self.assertEqual(
                    len(lines), 7, f"the command printed {len(lines)} lines"
                )
                self.assertEqual(code, 1)
                self.assertEqual(
                    sum(line.startswith(WRONG) for line in lines), 1, "WRONG lines"
                )
                self.assertTrue(lines[index].startswith(WRONG), lines[index][:60])
