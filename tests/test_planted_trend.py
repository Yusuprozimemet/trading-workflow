"""Day 12's planted trend ideas and the pass mark tried for trend.

C12.8: the pass mark of dip, tried on invented trend prices with the app's own MACD.
"""

import unittest

from tests import test_verdict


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
