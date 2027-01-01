"""Day 12, C12.3 to C12.6: the MACD rule as a strategy file, against the reference on main.

The rule is checked on hand-worked days, on the reference's own decisions for invented prices,
and on the app's tester and its future check. Invented prices only.
"""

import ast
import datetime
import importlib.util
import pathlib
import unittest

import numpy as np

from app.future import uses_the_future
from app.prices import invent
from app.strategy import load
from app.tester import run
from app.trend_prices import invent_trend

ROOT = pathlib.Path(__file__).resolve().parent.parent
MACD_FILE = ROOT / "strategies" / "macd.py"
spec = importlib.util.spec_from_file_location(
    "pass_mark_trend", ROOT / "checks" / "pass_mark_trend.py"
)
reference = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference)

RISING = [100.0 + i for i in range(60)]
FALLING = [158.0 - i for i in range(60)]


def closes(values):
    return np.array(values, dtype=float)[:, None]


def days_of(mask):
    # the 1-based days where a decision is true; more than five are told by their count and
    # ends, so a failure's report stays short and unittest does not shorten it
    days = [int(i) + 1 for i in np.flatnonzero(mask)]
    if len(days) > 5:
        return f"{len(days)} days, {days[0]} to {days[-1]}"
    return days


class MacdTest(unittest.TestCase):
    def macd(self):
        self.assertTrue(MACD_FILE.exists(), "there is no strategies/macd.py")
        return load(MACD_FILE)

    def test_the_line_and_its_sign(self):
        strategy = self.macd()
        line = strategy.indicators(closes(RISING), strategy.settings)["macd"]
        for row in (25, 39, 59):
            with self.subTest(day=row + 1):
                self.assertAlmostEqual(float(line[row, 0]), 7.00, places=4)
        line = strategy.indicators(closes(FALLING), strategy.settings)["macd"]
        for row in (25, 59):
            with self.subTest(day=row + 1):
                self.assertAlmostEqual(float(line[row, 0]), -7.00, places=4)

    def test_the_first_days(self):
        strategy = self.macd()
        ind = strategy.indicators(closes(RISING), strategy.settings)
        line = ind["macd"]
        self.assertTrue(
            bool((~np.isnan(line[:, 0])).any()), "macd has no value on any day"
        )
        first = int(np.flatnonzero(~np.isnan(line[:, 0]))[0]) + 1
        self.assertEqual(first, 26)
        line = ind["signal"]
        self.assertTrue(
            bool((~np.isnan(line[:, 0])).any()), "signal has no value on any day"
        )
        first = int(np.flatnonzero(~np.isnan(line[:, 0]))[0]) + 1
        self.assertEqual(first, 34)

    def test_a_crossing_not_a_state(self):
        strategy = self.macd()
        c = closes(RISING + FALLING + RISING)
        ind = strategy.indicators(c, strategy.settings)
        self.assertAlmostEqual(float(ind["macd"][60, 0]), 6.84, places=2)
        self.assertAlmostEqual(float(ind["signal"][60, 0]), 6.97, places=2)
        sell = strategy.sell(c, ind, strategy.settings)[:, 0]
        buy = strategy.buy(c, ind, strategy.settings)[:, 0]
        self.assertEqual(days_of(sell), [61])
        self.assertEqual(days_of(buy), [121])

    def test_flat_prices(self):
        strategy = self.macd()
        cases = {
            "flat": [50.0] * 60,
            "flat then rising": [50.0] * 60 + [51.0 + i for i in range(20)],
            "flat then falling": [50.0] * 60 + [49.0 - i for i in range(20)],
        }
        expected = {
            "flat": ([], []),
            "flat then rising": ([61], []),
            "flat then falling": ([], [61]),
        }
        for case, values in cases.items():
            with self.subTest(case=case):
                c = closes(values)
                ind = strategy.indicators(c, strategy.settings)
                buy = strategy.buy(c, ind, strategy.settings)[:, 0]
                sell = strategy.sell(c, ind, strategy.settings)[:, 0]
                self.assertEqual(days_of(buy), expected[case][0])
                self.assertEqual(days_of(sell), expected[case][1])

    def test_same_decisions_as_the_reference(self):
        strategy = self.macd()
        for seed in (1, 2, 3):
            for kind in ("random", "trend"):
                if kind == "random":
                    prices = invent(seed, "random")
                else:
                    prices = invent_trend(seed)
                for settings in (
                    reference.SETTINGS,
                    {"fast": 8, "slow": 32, "signal": 6},
                ):
                    with self.subTest(seed=seed, kind=kind, settings=settings):
                        c = prices.closes
                        mine = strategy.indicators(c, settings)
                        theirs = reference.indicators(c, settings)
                        mine_buy = strategy.buy(c, mine, settings)
                        theirs_buy = reference.buy(c, theirs, settings)
                        self.assertTrue(
                            np.array_equal(mine_buy, theirs_buy),
                            "buy differs from the reference",
                        )
                        mine_sell = strategy.sell(c, mine, settings)
                        theirs_sell = reference.sell(c, theirs, settings)
                        self.assertTrue(
                            np.array_equal(mine_sell, theirs_sell),
                            "sell differs from the reference",
                        )

    def test_it_runs_in_the_same_tester(self):
        strategy = self.macd()
        self.assertIsNone(strategy.short)
        self.assertIsNone(strategy.cover)
        with open(MACD_FILE, encoding="utf8") as handle:
            tree = ast.parse(handle.read())
        modules = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                modules.append(node.module)
        self.assertEqual(sorted(set(modules)), ["numpy"])
        first = datetime.date(2024, 11, 1)
        cases = (
            ("random", invent(1, "random"), None, 2385),
            ("random", invent(1, "random"), first, 451),
            ("trend", invent_trend(1), None, 1505),
            ("trend", invent_trend(1), first, 313),
        )
        for kind, prices, start, want in cases:
            with self.subTest(kind=kind, first=start):
                got = len(run(strategy, prices, first=start).trades)
                self.assertEqual(got, want)

    def test_it_reads_no_future(self):
        strategy = self.macd()
        for kind, prices in (
            ("random", invent(1, "random")),
            ("trend", invent_trend(1)),
        ):
            with self.subTest(kind=kind):
                self.assertIsNone(uses_the_future(strategy, prices))


if __name__ == "__main__":
    unittest.main()
