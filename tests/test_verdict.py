import math
import pathlib
import unittest
from decimal import Decimal

ROOT = pathlib.Path(__file__).resolve().parent.parent


class VerdictHelpers:
    def verdict_module(self):
        if not (ROOT / "app" / "verdict.py").exists():
            self.fail("there is no app/verdict.py")
        import app.verdict

        return app.verdict


def _series(t, n=565, shift=0.0):
    """n days alternating +1 and -1, centred, then moved up so that t is `t` (plus `shift`)."""
    base = [(-1) ** i for i in range(n)]
    m = sum(base) / n
    base = [b - m for b in base]
    s = math.sqrt(sum(b * b for b in base) / (n - 1))
    mu = t * s / math.sqrt(n) + shift
    return [b + mu for b in base]


class LuckTest(VerdictHelpers, unittest.TestCase):
    def test_three_series_by_hand(self):
        v = self.verdict_module()
        series = [1, 2, 3, 4, 5]
        self.assertEqual(round(v.luck(series), 4), 0.0066)
        self.assertEqual(round(v.luck([Decimal(x) for x in series]), 4), 0.0066)
        self.assertEqual(round(v.luck([3, -1, 4, -1, 5, -9, 2, 6]), 4), 0.2653)
        self.assertEqual(round(v.luck([1, 2]), 4), 0.1024)  # one degree of freedom
        self.assertEqual(
            round(v.luck([0.5, -0.2, 0.1, 0.4, -0.3, 0.2, 0.3, -0.1, 0.2, 0.1]), 4),
            0.0872,
        )
        # the same amounts with their signs turned give 1 minus the figure
        for series, expected in (
            ([1, 2, 3, 4, 5], 0.9934),
            ([3, -1, 4, -1, 5, -9, 2, 6], 0.7347),
            ([0.5, -0.2, 0.1, 0.4, -0.3, 0.2, 0.3, -0.1, 0.2, 0.1], 0.9128),
        ):
            turned = [-x for x in series]
            self.assertEqual(round(v.luck(turned), 4), round(1 - v.luck(series), 4))
            self.assertEqual(round(v.luck(turned), 4), expected)

    def test_no_evidence_is_one(self):
        v = self.verdict_module()
        self.assertEqual(v.luck([]), 1.0)
        self.assertEqual(v.luck([Decimal("12.50")]), 1.0)
        self.assertEqual(v.luck([Decimal("0.10")] * 5), 1.0)
        self.assertEqual(v.luck([0.1] * 5), 1.0)
        self.assertEqual(v.luck([0.1] * 3), 1.0)
        self.assertEqual(v.luck([-3] * 5), 1.0)
        # different amounts that are the same float: a float deviation of exactly 0.0
        almost = [Decimal("0.1"), Decimal("0.1000000000000000000001")] + [
            Decimal("0.1")
        ] * 3
        self.assertEqual(v.luck(almost), 1.0)

    def test_565_days(self):
        v = self.verdict_module()
        self.assertEqual(round(v.luck(_series(1.6476)), 4), 0.05)
        self.assertEqual(round(v.luck(_series(1.9642)), 4), 0.025)
        self.assertLess(v.luck(_series(1.6476, shift=0.01)), v.luck(_series(1.6476)))
        # the helper's t, so that a failure here points at the helper and not at luck
        days = _series(1.6476)
        m = sum(days) / len(days)
        s = math.sqrt(sum((x - m) ** 2 for x in days) / (len(days) - 1))
        self.assertEqual(round(m / (s / math.sqrt(len(days))), 4), 1.6476)


class LimitTest(VerdictHelpers, unittest.TestCase):
    def test_halves_each_time(self):
        v = self.verdict_module()
        self.assertEqual([v.limit(n) for n in range(4)], [0.05, 0.025, 0.0125, 0.00625])


class VerdictTest(VerdictHelpers, unittest.TestCase):
    def test_the_six_rows(self):
        v = self.verdict_module()
        D = Decimal
        self.assertEqual(
            v.verdict(29, D("500.00"), D("400.00"), 0.001, 0.05), v.NOT_ENOUGH
        )
        self.assertEqual(v.verdict(30, D("-12.34"), D("400.00"), 0.001, 0.05), v.FAIL)
        self.assertEqual(
            v.verdict(30, D("0.00"), D("400.00"), 0.001, 0.05), v.NOT_ENOUGH
        )
        self.assertEqual(
            v.verdict(30, D("12.34"), D("0.00"), 0.001, 0.05), v.NOT_ENOUGH
        )
        self.assertEqual(
            v.verdict(30, D("12.34"), D("-5.00"), 0.001, 0.05), v.NOT_ENOUGH
        )
        self.assertEqual(v.verdict(30, D("12.34"), D("6.00"), 0.2, 0.05), v.NOT_ENOUGH)
        self.assertEqual(v.verdict(30, D("12.34"), D("6.00"), 0.001, 0.05), v.PASS)
        self.assertEqual(v.verdict(30, D("-12.34"), D("1.00"), 0.9, 0.05), v.FAIL)

    def test_the_edges(self):
        v = self.verdict_module()
        D = Decimal
        self.assertEqual(v.verdict(29, D("-0.01"), D("-0.01"), 0.9, 0.05), v.NOT_ENOUGH)
        self.assertEqual(v.verdict(30, D("-0.01"), D("-0.01"), 0.9, 0.05), v.FAIL)
        self.assertEqual(v.verdict(30, D("0"), D("5.00"), 0.001, 0.05), v.NOT_ENOUGH)
        self.assertEqual(v.verdict(30, 0, D("5.00"), 0.001, 0.05), v.NOT_ENOUGH)
        self.assertEqual(v.verdict(30, D("12.34"), D("6.00"), 0.05, 0.05), v.NOT_ENOUGH)
        self.assertEqual(
            v.verdict(30, D("12.34"), D("6.00"), 0.025, v.limit(1)), v.NOT_ENOUGH
        )
        self.assertEqual(v.verdict(30, D("12.34"), D("0.01"), 0.0499, 0.05), v.PASS)
