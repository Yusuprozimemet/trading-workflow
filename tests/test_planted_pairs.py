"""Day 11's planted pairs ideas and the pass mark tried for pairs.

C11.11 to C11.14: the worthless, tuned and good pairs ideas on 100 invented price sets each; the three
pairs cheats and the pairs idea changed after its lock; the judge and the command. Each price set
runs in a temporary home of its own, and the sets are worked out once per process, never cached on disk.
"""

import contextlib
import io
import os
import pathlib
import subprocess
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
TUNED_TRIES = [{"days": d, "wide": w} for d in (30, 60, 90) for w in (1.5, 2.0, 2.5)]


def _pairs():
    import app.planted_pairs

    return app.planted_pairs


def _sets(idea):
    if idea not in _SETS:
        if not _SETS:
            print(f"planted pairs: {os.cpu_count()} cores", file=sys.stderr)
        _SETS[idea] = _pairs().the_sets(idea, SEEDS[idea])
    return _SETS[idea]


class TryPassMarkPairsTest(unittest.TestCase):
    """C11.10: the pass mark of dip, tried on invented pairs; one run of 200 sets, about 20 s."""

    lines = test_verdict.TryPassMarkTest.lines

    def test_the_pass_mark_holds_for_pairs(self):
        done = test_verdict._run_trial(kind="pairs")
        if "invalid choice: 'pairs'" in done.stderr:
            self.fail("try-pass-mark knows dip only: it exits 2 on pairs")
        found = self.lines(done)
        for name, (passed, failed, not_enough, _) in found.items():
            with self.subTest(line=name):
                self.assertEqual(passed + failed + not_enough, 100)
        self.assertLessEqual(found["worthless"][0], 5)
        self.assertGreaterEqual(found["good"][0], 95)
        self.assertGreaterEqual(found["good"][3], 30)
        self.assertEqual(done.returncode, 0)


class PlantedPairsTest(unittest.TestCase):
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
        self._has(results, "end")
        n = sum(r["end"] != "pass" for r in results)
        self.assertGreaterEqual(n, 95, "tuned sets not a pass")

    def test_tuned_counts_9_tries(self):
        for i, (seed, result) in enumerate(zip(SEEDS["tuned"], _sets("tuned"))):
            self._has([result], "tries")
            self.assertTrue(
                result["tries"] == TUNED_TRIES,
                f"set {seed} (index {i}) does not have the 9 tries",
            )

    def test_good_passes(self):
        results = _sets("good")
        self._has(results, "end")
        n = sum(r["end"] == "pass" for r in results)
        self.assertGreaterEqual(n, 95, "good sets passed")

    def test_the_three_cheats_are_refused(self):
        for name in (
            "pairs_whole_history.py",
            "pairs_ahead.py",
            "pairs_ratio_of_means.py",
        ):
            with self.subTest(name):
                result = _pairs().cheat(name)
                self.assertEqual(result["end"], "refused", name)
                reason = result["reason"] or ""
                self.assertTrue(
                    reason.startswith("used the future: the decision to "), name
                )
                if name in ("pairs_whole_history.py", "pairs_ahead.py"):
                    self.assertTrue(reason.endswith(" are taken away"), name)
                self.assertFalse(result["opened"], f"{name} opened the newer prices")
                self.assertEqual(len(result["tries"]), 0, f"{name}'s tries")

    def test_changed_after_its_lock_is_refused(self):
        pairs = ROOT / "strategies" / "pairs.py"
        before = pairs.read_bytes()
        changed = _pairs().changed_after_its_lock()
        self.assertEqual(changed["end"], "refused")
        reason = changed["reason"] or ""
        self.assertTrue(reason.startswith("changed after it was locked: "), reason[:60])
        self.assertFalse(changed["opened"], "the changed idea opened the newer prices")
        same = _pairs().changed_after_its_lock(edit=False)
        self.assertEqual(same["end"], "pass")
        # the edit is made in the home's copy, never in the repository's file
        self.assertTrue(pairs.read_bytes() == before, "strategies/pairs.py was changed")


SEVEN = [
    "worthless: not a pass in 99 of 100 (24 reached the newer prices)",
    "tuned: not a pass in 100 of 100 (53 reached the newer prices, 9 tries each)",
    "good: pass in 100 of 100",
    "cheating, pairs_whole_history.py: refused: used the future",
    "cheating, pairs_ahead.py: refused: used the future",
    "cheating, pairs_ratio_of_means.py: refused: used the future",
    "changed after its lock: refused: changed after it was locked",
]
WRONG = "WRONG: "
CHEATS = ("pairs_whole_history.py", "pairs_ahead.py", "pairs_ratio_of_means.py")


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
    """The seven lines' results, as the five parts run_pairs returns them."""
    worthless = (
        _many(1, "pass", opened=True)
        + _many(23, "fail", opened=True)
        + _many(76, "not locked")
    )
    tuned = _many(53, "fail", opened=True, tries=[{}] * 9) + _many(
        47, "not locked", tries=[{}] * 9
    )
    good = _many(100, "pass", opened=True)
    cheats = {
        name: _r(
            "refused",
            "used the future: the decision to short S01 on 2016-02-15 changes when the prices after 2016-02-15 are taken away",
        )
        for name in CHEATS
    }
    changed = _r(
        "refused",
        "changed after it was locked: pairs.py no longer matches its fingerprint",
    )
    return [worthless, tuned, good, cheats, changed]


def _wrong_cases():
    """Eight stand-ins, each with one answer wrong, as (name, stand-in, index of the wrong line)."""
    cases = []
    stand = _stand_in()
    stand[0] = _many(94, "not locked") + _many(6, "pass", opened=True)
    cases.append(("94 worthless not a pass", stand, 0))
    stand = _stand_in()
    stand[1] = _many(94, "not locked", tries=[{}] * 9) + _many(
        6, "pass", opened=True, tries=[{}] * 9
    )
    cases.append(("94 tuned not a pass", stand, 1))
    stand = _stand_in()
    stand[1][0]["tries"] = [{}] * 8
    cases.append(("a tuned result with 8 tries", stand, 1))
    stand = _stand_in()
    stand[2] = _many(94, "pass", opened=True) + _many(6, "fail", opened=True)
    cases.append(("94 good a pass", stand, 2))
    stand = _stand_in()
    stand[3]["pairs_whole_history.py"] = _r("not locked")
    cases.append(("a cheat not refused", stand, 3))
    stand = _stand_in()
    stand[3]["pairs_ahead.py"] = _r("not locked")
    cases.append(("a second cheat not refused", stand, 4))
    stand = _stand_in()
    stand[3]["pairs_ratio_of_means.py"] = _r("not locked")
    cases.append(("a third cheat not refused", stand, 5))
    stand = _stand_in()
    stand[4] = _r("pass", opened=True)
    cases.append(("a changed idea with a verdict", stand, 6))
    return cases


def _boundary():
    """95 of 100 right on each of the three ideas: the mark itself, which is still right."""
    stand = _stand_in()
    stand[0] = _many(95, "not locked") + _many(5, "pass", opened=True)
    stand[1] = _many(95, "not locked", tries=[{}] * 9) + _many(
        5, "pass", opened=True, tries=[{}] * 9
    )
    stand[2] = _many(95, "pass", opened=True) + _many(5, "fail", opened=True)
    return stand


def _command(stand_in, kind="pairs"):
    """Run the planted command with run_pairs standing in; return its exit code and printed lines."""
    import app.__main__

    out = io.StringIO()
    with (
        mock.patch("app.planted_pairs.run_pairs", return_value=stand_in),
        contextlib.redirect_stdout(out),
    ):
        code = app.__main__.main(["planted", kind])
    return code, out.getvalue().splitlines()


class PlantedPairsCommandTest(unittest.TestCase):
    def test_seven_lines(self):
        code, lines = _command(_stand_in())
        self.assertEqual(len(lines), 7, f"the command printed {len(lines)} lines")
        for i, (got, want) in enumerate(zip(lines, SEVEN)):
            self.assertTrue(got == want, f"line {i + 1}: {got[:60]}")
        self.assertEqual(code, 0)

    def test_a_wrong_answer_fails_the_command(self):
        judge = _pairs().judge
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

    def test_trend_is_not_built(self):
        proc = subprocess.run(
            [sys.executable, "-m", "app", "planted", "trend"],
            check=False,
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout.strip(), 'kind "trend" is not built yet')
