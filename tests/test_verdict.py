import datetime
import math
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
EIGHT_DAYS = [datetime.date(2024, 1, day) for day in (2, 3, 4, 5, 8, 9, 10, 11)]
# one row per day: AAA's close, then BBB's
EIGHT_CLOSES = [
    [20.00, 50.00],
    [21.37, 49.00],
    [22.10, 48.00],
    [23.45, 47.11],
    [23.00, 46.00],
    [24.00, 47.50],
    [19.99, 48.25],
    [20.50, 51.30],
]
# both shares rise 1% a day
RISING_CLOSES = [
    [20.00, 50.00],
    [20.20, 50.50],
    [20.40, 51.01],
    [20.61, 51.52],
    [20.81, 52.03],
    [21.02, 52.55],
    [21.23, 53.08],
    [21.44, 53.61],
]
# buys both shares on the first day and never sells
BUY_FIRST = """import numpy as np

SETTINGS = {}


def indicators(close, settings):
    return {}


def buy(close, ind, settings):
    decided = np.zeros(close.shape, dtype=bool)
    decided[0, :] = True
    return decided


def sell(close, ind, settings):
    return np.zeros(close.shape, dtype=bool)
"""


class VerdictHelpers:
    def verdict_module(self):
        if not (ROOT / "app" / "verdict.py").exists():
            self.fail("there is no app/verdict.py")
        import app.verdict

        return app.verdict

    def named(self, module, name):
        if not hasattr(module, name):
            self.fail(f"app.verdict has no {name}")
        return getattr(module, name)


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


class HoldingTest(VerdictHelpers, unittest.TestCase):
    def prices(self, days, closes, shares):
        from app.prices import Prices

        return Prices(
            seed=None,
            kind="folder",
            days=list(days),
            shares=list(shares),
            closes=np.array(closes, dtype=np.float64),
            falls={share: [] for share in shares},
        )

    def test_holding_by_hand(self):
        v = self.verdict_module()
        holding = self.named(v, "holding")
        h = holding(
            self.prices(EIGHT_DAYS, EIGHT_CLOSES, ("AAA", "BBB")),
            EIGHT_DAYS,
            Decimal("857.14"),
            Decimal("0.001"),
        )
        self.assertEqual(h.each, Decimal("428.57"))
        self.assertEqual(h.proceeds, [Decimal("439.28"), Decimal("439.71")])
        self.assertEqual(h.cost_bought, [Decimal("0.43"), Decimal("0.43")])
        self.assertEqual(h.cost_sold, [Decimal("0.44"), Decimal("0.44")])
        self.assertEqual(h.costs, Decimal("1.74"))
        self.assertEqual(h.profit, Decimal("20.11"))
        expected = [
            "-0.86",
            "20.79",
            "7.07",
            "21.30",
            "-19.16",
            "34.28",
            "-79.49",
            "36.18",
        ]
        self.assertEqual(len(h.daily), 8)
        # one day at a time: a list's failure message cuts it short ("[N chars]")
        for day, (got, text) in enumerate(zip(h.daily, expected), start=1):
            self.assertEqual(got, Decimal(text), f"day {day}")
        self.assertEqual(sum(h.daily), h.profit)

    def test_short_and_late_tests(self):
        from app.strategy import load
        from app.tester import run

        v = self.verdict_module()
        holding = self.named(v, "holding")
        above_holding = self.named(v, "above_holding")
        eight = self.prices(EIGHT_DAYS, EIGHT_CLOSES, ("AAA", "BBB"))
        # days that start on the set's third row: bought at 22.10 and 48.00
        late = holding(eight, EIGHT_DAYS[2:], Decimal("857.14"), Decimal("0.001"))
        self.assertEqual(late.proceeds, [Decimal("397.54"), Decimal("458.03")])
        self.assertEqual(late.profit, Decimal("-3.29"))
        listed = load(str(ROOT / "tests/strategies/listed.py"))
        # one day: no day before the last, so no money in the market
        one = above_holding(run(listed, eight, first=EIGHT_DAYS[-1]), eight)
        self.assertEqual(one.money, Decimal(0))
        self.assertEqual(len(one.daily), 1)
        # no day at all
        none = above_holding(
            run(listed, eight, first=datetime.date(2024, 1, 12)), eight
        )
        self.assertEqual(none.money, Decimal(0))
        self.assertEqual(none.holding.proceeds, [])
        self.assertEqual(none.daily, [])
        self.assertEqual(none.profit, Decimal(0))

    def test_above_holding_by_hand(self):
        from app.strategy import load
        from app.tester import run

        v = self.verdict_module()
        above_holding = self.named(v, "above_holding")
        eight = self.prices(EIGHT_DAYS, EIGHT_CLOSES, ("AAA", "BBB"))
        result = run(load(str(ROOT / "tests/strategies/listed.py")), eight)
        a = above_holding(result, eight)
        self.assertEqual(a.money, Decimal("857.14"))
        self.assertEqual(a.profit, Decimal("19.31"))
        self.assertEqual(a.profit_costs_doubled, Decimal("15.00"))
        self.assertEqual(len(a.daily), 8)
        self.assertEqual(sum(a.daily), Decimal("19.31"))
        self.assertEqual(a.holding.profit, Decimal("20.11"))

    def test_a_rising_market_is_no_profit(self):
        from app.strategy import load
        from app.tester import run

        v = self.verdict_module()
        above_holding = self.named(v, "above_holding")
        prices = self.prices(EIGHT_DAYS, RISING_CLOSES, ("AAA", "BBB"))
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "buy_first.py"
            path.write_bytes(BUY_FIRST.encode("utf8"))
            result = run(load(str(path)), prices)
        self.assertEqual(result.profit, Decimal("118.85"))
        self.assertEqual(len(result.trades), 2)
        a = above_holding(result, prices)
        self.assertEqual(a.money, Decimal("1714.29"))
        self.assertEqual(a.holding.each, Decimal("857.15"))
        self.assertEqual(a.holding.profit, Decimal("120.04"))
        self.assertEqual(a.profit, Decimal("-1.19"))
        self.assertTrue(a.profit < 0)


LINE = re.compile(
    r"^(worthless|good): pass (\d+), fail (\d+), not enough evidence (\d+) of 100; "
    r"(\d+) trades on average$"
)


def _run_trial(*extra, kind="dip"):
    """Run `python -m app try-pass-mark <kind>` with these options, from the repository's root."""
    env = dict(os.environ, PYTHONPATH=str(ROOT))
    return subprocess.run(
        [sys.executable, "-m", "app", "try-pass-mark", kind, *extra],
        check=False,
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )


class TryPassMarkTest(unittest.TestCase):
    """The 200 invented sets take about 25 s a run: the run without --limit is shared."""

    @classmethod
    def setUpClass(cls):
        cls.done = _run_trial()

    def lines(self, done):
        """{"worthless": (pass, fail, not enough, trades), "good": (...)} from the two lines."""
        printed = done.stdout.splitlines()
        if "invalid choice: 'try-pass-mark'" in done.stderr:
            self.fail("app knows no try-pass-mark: invalid choice: 'try-pass-mark'")
        # a fixed message: stderr may hold an absolute path, which break.py refuses
        self.assertEqual(len(printed), 2, "the trial did not print two lines")
        found = {}
        for text in printed:
            match = LINE.match(text)
            self.assertIsNotNone(match, f"not the trial's form: {text}")
            found[match.group(1)] = tuple(int(g) for g in match.groups()[1:])
        self.assertEqual(sorted(found), ["good", "worthless"])
        return found

    def test_worthless_rarely_passes(self):
        found = self.lines(self.done)
        self.assertLessEqual(found["worthless"][0], 5)

    def test_good_passes(self):
        found = self.lines(self.done)
        self.assertGreaterEqual(found["good"][0], 95)
        self.assertGreaterEqual(found["good"][3], 30)
        self.assertEqual(self.done.returncode, 0)

    def test_counts_add_up(self):
        found = self.lines(self.done)
        for name, (passed, failed, not_enough, _) in found.items():
            with self.subTest(line=name):
                self.assertEqual(passed + failed + not_enough, 100)

    def test_without_the_limit(self):
        limited = _run_trial("--limit", "1")
        shared = self.lines(self.done)
        found = self.lines(limited)
        for name in ("worthless", "good"):
            self.assertEqual(found[name][1], shared[name][1])
            self.assertEqual(found[name][3], shared[name][3])
        self.assertGreater(found["worthless"][0], 5)
        self.assertEqual(limited.returncode, 1)

    def test_only_dip(self):
        done = _run_trial(kind="random")
        self.assertEqual(done.returncode, 2)
        self.assertTrue(
            "invalid choice: 'random'" in done.stderr, "the kind random was not refused"
        )
