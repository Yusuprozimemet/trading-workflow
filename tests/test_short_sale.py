import datetime
import json
import pathlib
import tempfile
import unittest
from decimal import Decimal

import numpy as np

from app.prices import Prices
from app.strategy import Strategy, load
from app.tester import run
from tests.test_tester import TesterHelpers

D = Decimal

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


class ShortSaleTest(TesterHelpers, unittest.TestCase):
    LATE = [[50.00, 10.00]] * 5 + [[55.00, 10.00]]

    def hand(self, closes=CLOSES):
        days = [datetime.date(2024, 1, d) for d in (2, 3, 4, 5, 8, 9)]
        return self.prices(days, closes, ("AAA", "BBB"))

    def strategy(self):
        return load("tests/strategies/listed_short.py")

    def settings(self, **kinds):
        settings = {"buy": [], "sell": [], "short": [], "cover": []}
        settings.update(kinds)
        return settings

    def test_the_hand_trade(self):
        result = run(self.strategy(), self.hand())
        self.assertEqual(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {
                "share": "AAA",
                "side": "short",
                "decided": datetime.date(2024, 1, 2),
                "sold": datetime.date(2024, 1, 3),
                "sold_at": D("50.00"),
                "shares": D("20"),
                "bought": datetime.date(2024, 1, 8),
                "bought_at": D("50.00"),
                "proceeds": D("1000.00"),
                "amount": D("1000.00"),
                "cost_sold": D("1.00"),
                "cost_bought": D("1.00"),
                "borrow": D("0.21"),
                "profit": D("-2.21"),
                "at_end": False,
            },
        )
        self.same(result.profit, D("-2.21"))
        self.same(result.costs, D("2.21"))
        self.same(result.profit_costs_doubled, D("-4.42"))
        # the rate is the run's: at 0 a year the same trade owes nothing for borrowing
        free = run(self.strategy(), self.hand(), borrow_rate="0")
        self.check_trade(free.trades[0], {"borrow": D("0.00"), "profit": D("-2.00")})

    def test_an_open_short_sale_adds_nothing(self):
        result = run(self.strategy(), self.hand())
        self.same(
            [day.value for day in result.days],
            [
                D("2000.00"),
                D("1999.00"),
                D("2198.94"),
                D("2118.87"),
                D("1997.79"),
                D("1997.79"),
            ],
        )
        self.same(
            [day.in_market for day in result.days],
            [D(0), D(1000), D(1000), D(1000), D(0), D(0)],
        )
        self.assertNotEqual(result.days[1].value, D("2999.00"))
        self.assertNotEqual(result.days[1].value, D("3999.00"))

    def test_open_at_the_end(self):
        result = run(
            self.strategy(),
            self.hand(self.LATE),
            self.settings(short=[[4, 1]]),
        )
        self.assertEqual(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {
                "side": "short",
                "at_end": True,
                "sold": datetime.date(2024, 1, 8),
                "bought": datetime.date(2024, 1, 9),
                "bought_at": D("55.00"),
                "amount": D("1100.00"),
                "cost_bought": D("1.10"),
                "cost_sold": D("1.00"),
                "borrow": D("0.09"),
                "profit": D("-102.19"),
            },
        )
        self.same(result.days[4].value, D("1999.00"))
        self.same(result.days[5].value, D("1897.81"))
        self.same(result.profit, D("-102.19"))

    def test_too_late_to_open(self):
        result = run(
            self.strategy(),
            self.hand(self.LATE),
            self.settings(short=[[5, 1], [4, 2]]),
        )
        self.assertEqual(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {
                "share": "BBB",
                "side": "short",
                "sold": datetime.date(2024, 1, 8),
                "at_end": True,
            },
        )

    def test_the_other_side_closes_nothing(self):
        result = run(
            self.strategy(),
            self.hand(),
            self.settings(short=[[1, 1]], cover=[[4, 1]], sell=[[2, 1]]),
        )
        self.same(result.days[2].value, D("2198.94"))
        self.assertEqual(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {"side": "short", "bought": datetime.date(2024, 1, 8)},
        )

        result = run(
            self.strategy(),
            self.hand(),
            self.settings(buy=[[1, 1]], cover=[[2, 1]]),
        )
        self.assertEqual(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {
                "side": "long",
                "borrow": D("0.00"),
                "at_end": True,
                "bought": datetime.date(2024, 1, 3),
                "sold": datetime.date(2024, 1, 9),
            },
        )

    def test_one_open_trade_a_share(self):
        result = run(
            self.strategy(),
            self.hand(),
            self.settings(short=[[1, 1]], cover=[[4, 1]], buy=[[2, 1]]),
        )
        self.assertEqual(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {"side": "short", "bought": datetime.date(2024, 1, 8)},
        )

        result = run(
            self.strategy(),
            self.hand(),
            self.settings(buy=[[1, 1]], short=[[2, 1]]),
        )
        self.assertEqual(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {"side": "long", "borrow": D("0.00"), "at_end": True},
        )

        result = run(
            self.strategy(),
            self.hand(),
            self.settings(buy=[[1, 1]], short=[[1, 1]]),
        )
        self.assertEqual(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {
                "side": "long",
                "bought": datetime.date(2024, 1, 3),
                "bought_at": D("50.00"),
            },
        )

        result = run(
            self.strategy(),
            self.hand(),
            self.settings(short=[[1, 1]], cover=[[3, 1]], buy=[[3, 1]]),
        )
        self.assertEqual(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {
                "side": "short",
                "bought": datetime.date(2024, 1, 5),
                "bought_at": D("44.00"),
                "at_end": False,
            },
        )

    def test_the_record(self):
        record = run(self.listed(), self.eight()).to_dict()
        self.assertEqual(len(record["trades"]), 3)
        for trade in record["trades"]:
            self.assertIn("side", trade)
            self.same(trade["side"], "long")
            self.assertIn("borrow", trade)
            self.same(trade["borrow"], "0.00")
        self.same(record["profit"], "39.42")

        record = run(self.strategy(), self.hand()).to_dict()
        self.same(json.loads(json.dumps(record)), record)
        self.assertEqual(len(record["trades"]), 1)
        self.assertIn("side", record["trades"][0])
        self.same(record["trades"][0]["side"], "short")
        self.same(record["trades"][0]["borrow"], "0.21")
