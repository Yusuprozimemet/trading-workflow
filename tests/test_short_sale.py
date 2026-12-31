import datetime
import pathlib
import tempfile
import unittest

import numpy as np

from app.prices import Prices
from app.strategy import Strategy, load
from app.tester import run

BASE = """import numpy as np

SETTINGS = {}


def indicators(close, settings):
    return {}


def buy(close, ind, settings):
    return np.zeros(close.shape, dtype=bool)


def sell(close, ind, settings):
    return np.zeros(close.shape, dtype=bool)
"""

SHORT = """

def short(close, ind, settings):
    return np.zeros(close.shape, dtype=bool)
"""

COVER = """

def cover(close, ind, settings):
    return np.zeros(close.shape, dtype=bool)
"""

CLOSES = [
    [50.00, 10.00],
    [50.00, 10.00],
    [40.00, 10.00],
    [44.00, 10.00],
    [50.00, 10.00],
    [50.00, 10.00],
]


class ShortFileTest(unittest.TestCase):
    def strategy_file(self, text):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = pathlib.Path(directory.name) / "strategy.py"
        path.write_bytes(text.encode("utf8"))
        return str(path)

    def six_days(self):
        days = [datetime.date(2024, 1, d) for d in (2, 3, 4, 5, 8, 9)]
        shares = ["AAA", "BBB"]
        return Prices(
            seed=None,
            kind="folder",
            days=days,
            shares=shares,
            closes=np.array(CLOSES, dtype=np.float64),
            falls={share: [] for share in shares},
        )

    def test_the_two_new_parts(self):
        bbrsi = load("strategies/bbrsi.py")
        listed = load("tests/strategies/listed.py")
        self.assertIsNone(bbrsi.short)
        self.assertIsNone(bbrsi.cover)
        self.assertIsNone(listed.short)
        self.assertIsNone(listed.cover)

        strategy = load("tests/strategies/listed_short.py")
        self.assertEqual(getattr(strategy.short, "__name__", None), "short")
        self.assertEqual(getattr(strategy.cover, "__name__", None), "cover")
        self.assertEqual(sorted(strategy.settings), ["buy", "cover", "sell", "short"])
        closes = self.six_days().closes
        short_days = np.zeros((6, 2), dtype=bool)
        short_days[0, 0] = True
        cover_days = np.zeros((6, 2), dtype=bool)
        cover_days[3, 0] = True
        self.assertTrue(
            np.array_equal(strategy.short(closes, {}, strategy.settings), short_days)
        )
        self.assertTrue(
            np.array_equal(strategy.cover(closes, {}, strategy.settings), cover_days)
        )

        def f(close, ind, settings):
            return None

        six = Strategy("six", {}, f, f, f, [])
        self.assertIsNone(six.short)
        self.assertIsNone(six.cover)

    def test_one_without_the_other(self):
        path = self.strategy_file(BASE + SHORT)
        with self.assertRaises(ValueError) as caught:
            load(path)
        self.assertEqual(
            str(caught.exception).replace(path, "<file>"),
            "<file> has short and no cover",
        )

        path = self.strategy_file(BASE + COVER)
        with self.assertRaises(ValueError) as caught:
            load(path)
        self.assertEqual(
            str(caught.exception).replace(path, "<file>"),
            "<file> has cover and no short",
        )

    def test_a_bad_answer_is_refused(self):
        prices = self.six_days()

        short_text = (
            BASE
            + """

def short(close, ind, settings):
    return np.zeros((5, close.shape[1]), dtype=bool)
"""
            + COVER
        )
        path = self.strategy_file(short_text)
        # loaded inside, so that a refusal by load is compared too, its path replaced
        with self.assertRaises(ValueError) as caught:
            run(load(path), prices)
        self.assertEqual(
            str(caught.exception).replace(path, "<file>"),
            "<file>: short gave 5 days for 6",
        )

        cover_text = (
            BASE
            + SHORT
            + """

def cover(close, ind, settings):
    return np.zeros(close.shape)
"""
        )
        path = self.strategy_file(cover_text)
        # loaded inside, so that a refusal by load is compared too, its path replaced
        with self.assertRaises(ValueError) as caught:
            run(load(path), prices)
        self.assertEqual(
            str(caught.exception).replace(path, "<file>"),
            "<file>: cover gave numbers, not yes or no",
        )
