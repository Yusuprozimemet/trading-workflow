"""Day 11's planted pairs ideas and the pass mark tried for pairs."""

import unittest

from tests import test_verdict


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
