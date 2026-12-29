import datetime
import pathlib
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
LISTED_FILE = "tests/strategies/listed.py"
WHOLE = """import numpy as np

SETTINGS = {{}}


def indicators(close, settings):
    return {{}}


def buy(close, ind, settings):
    return {buy}


def sell(close, ind, settings):
    return np.zeros(close.shape, dtype=bool)
"""


class TesterHelpers:
    def same(self, got, expected):
        self.assertTrue(got == expected, f"{got!r} != {expected!r}")

    def runner(self):
        if not (ROOT / "app" / "tester.py").exists():
            self.fail("there is no app/tester.py")
        from app.tester import run

        return run

    def listed(self):
        from app.strategy import load

        return load(LISTED_FILE)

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

    def eight(self):
        return self.prices(EIGHT_DAYS, EIGHT_CLOSES, ("AAA", "BBB"))

    def check_trade(self, trade, fields):
        for name, expected in fields.items():
            self.assertIn(name, trade._fields, f"a trade has no field {name}")
            got = getattr(trade, name)
            self.assertTrue(
                got == expected, f"{trade.share} {name}: {got!r} != {expected!r}"
            )


class HandTradesTest(TesterHelpers, unittest.TestCase):
    def test_three_trades_to_the_cent(self):
        run = self.runner()
        result = run(self.listed(), self.eight())
        self.same(len(result.trades), 3)
        self.check_trade(
            result.trades[0],
            {
                "share": "AAA",
                "decided": datetime.date(2024, 1, 2),
                "bought": datetime.date(2024, 1, 3),
                "bought_at": Decimal("21.37"),
                "sold": datetime.date(2024, 1, 5),
                "sold_at": Decimal("23.45"),
                "proceeds": Decimal("1097.33"),
                "cost_bought": Decimal("1.00"),
                "cost_sold": Decimal("1.10"),
                "profit": Decimal("95.23"),
                "at_end": False,
            },
        )
        self.check_trade(
            result.trades[1],
            {
                "share": "AAA",
                "decided": datetime.date(2024, 1, 8),
                "bought": datetime.date(2024, 1, 9),
                "bought_at": Decimal("24.00"),
                "sold": datetime.date(2024, 1, 10),
                "sold_at": Decimal("19.99"),
                "proceeds": Decimal("832.92"),
                "cost_bought": Decimal("1.00"),
                "cost_sold": Decimal("0.83"),
                "profit": Decimal("-168.91"),
                "at_end": False,
            },
        )
        self.check_trade(
            result.trades[2],
            {
                "share": "BBB",
                "decided": datetime.date(2024, 1, 5),
                "bought": datetime.date(2024, 1, 8),
                "bought_at": Decimal("46.00"),
                "sold": datetime.date(2024, 1, 11),
                "sold_at": Decimal("51.30"),
                "proceeds": Decimal("1115.22"),
                "cost_bought": Decimal("1.00"),
                "cost_sold": Decimal("1.12"),
                "profit": Decimal("113.10"),
                "at_end": True,
            },
        )

    def test_rounding(self):
        run = self.runner()
        settings = {"buy": [[1, 1]], "sell": [[2, 1]]}
        days = EIGHT_DAYS[:3]
        cheap = self.prices(days, [[20.00], [20.00], [20.10]], ("AAA",))
        result = run(self.listed(), cheap, settings=settings)
        self.same(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {
                "cost_bought": Decimal("1.00"),
                "cost_sold": Decimal("1.01"),
                "profit": Decimal("2.99"),
            },
        )
        dear = self.prices(days, [[7.00], [7.00], [7000.00]], ("AAA",))
        result = run(self.listed(), dear, settings=settings)
        self.same(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {
                "proceeds": Decimal("1000000.00"),
                "cost_bought": Decimal("1.00"),
                "cost_sold": Decimal("1000.00"),
                "profit": Decimal("997999.00"),
            },
        )

    def test_values_day_by_day(self):
        run = self.runner()
        result = run(self.listed(), self.eight())
        self.same(len(result.days), 8)
        values = [
            Decimal(text)
            for text in (
                "2000.00",
                "1999.00",
                "2033.16",
                "2095.23",
                "2094.23",
                "2125.84",
                "1974.23",
                "2039.42",
            )
        ]
        self.same([day.value for day in result.days], values)
        in_market = [
            Decimal(text)
            for text in (
                "0",
                "1000",
                "1000",
                "0",
                "1000",
                "2000",
                "1000",
                "0",
            )
        ]
        self.same([day.in_market for day in result.days], in_market)
        self.same([day.day for day in result.days], EIGHT_DAYS)
        self.same(result.profit, Decimal("39.42"))
        self.same(result.costs, Decimal("6.05"))
        self.same(result.profit_costs_doubled, Decimal("33.37"))

    def test_decisions_that_do_nothing(self):
        run = self.runner()
        listed = self.listed()
        eight = self.eight()
        nothing = (
            {"buy": [[8, 1]], "sell": []},
            {"buy": [], "sell": [[1, 1], [3, 2]]},
            {"buy": [[7, 1]], "sell": []},
        )
        for settings in nothing:
            got = len(run(listed, eight, settings=settings).trades)
            self.assertTrue(got == 0, f"{settings}: {got!r} trades, not 0")
        result = run(
            listed, eight, settings={"buy": [[1, 1], [2, 1]], "sell": [[2, 1]]}
        )
        self.same(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {
                "share": "AAA",
                "decided": datetime.date(2024, 1, 2),
                "bought": datetime.date(2024, 1, 3),
                "bought_at": Decimal("21.37"),
                "sold": datetime.date(2024, 1, 4),
                "sold_at": Decimal("22.10"),
                "proceeds": Decimal("1034.16"),
                "cost_bought": Decimal("1.00"),
                "cost_sold": Decimal("1.03"),
                "profit": Decimal("32.13"),
                "at_end": False,
            },
        )

    def test_both_on_one_day(self):
        run = self.runner()
        result = run(
            self.listed(), self.eight(), settings={"buy": [[1, 1]], "sell": [[1, 1]]}
        )
        self.same(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {
                "share": "AAA",
                "decided": datetime.date(2024, 1, 2),
                "bought": datetime.date(2024, 1, 3),
                "bought_at": Decimal("21.37"),
                "sold": datetime.date(2024, 1, 11),
                "sold_at": Decimal("20.50"),
                "at_end": True,
            },
        )

    def test_first_day(self):
        run = self.runner()
        result = run(self.listed(), self.eight(), first=datetime.date(2024, 1, 5))
        self.same(len(result.trades), 2)
        bought = sorted(
            (trade.share, trade.bought, trade.bought_at) for trade in result.trades
        )
        expected = [
            ("AAA", datetime.date(2024, 1, 9), Decimal("24.00")),
            ("BBB", datetime.date(2024, 1, 8), Decimal("46.00")),
        ]
        self.same(bought, expected)
        self.same(result.profit, Decimal("-55.81"))
        self.same(len(result.days), 5)
        self.same(result.days[0].day, datetime.date(2024, 1, 5))
        self.same(result.days[0].value, Decimal("2000.00"))

        # from day 2: day 1's buy of AAA is before the test and is not traded
        result = run(self.listed(), self.eight(), first=datetime.date(2024, 1, 3))
        self.same(
            sorted((t.share, t.bought, t.bought_at) for t in result.trades), expected
        )
        self.same(len(result.days), 7)

        # a first day after the last: no days, no trades, no profit
        result = run(self.listed(), self.eight(), first=datetime.date(2024, 2, 1))
        self.same((result.days, result.trades), ([], []))
        self.same(result.profit, Decimal(0))


class TesterRefusesTest(TesterHelpers, unittest.TestCase):
    def refused(self, buy):
        run = self.runner()
        from app.strategy import load

        prices = self.eight()
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "strategy.py"
            path.write_bytes(WHOLE.format(buy=buy).encode("utf8"))
            strategy = load(str(path))
            try:
                run(strategy, prices)
            except ValueError as err:
                return str(err).replace(str(path), "<file>")
            except Exception as err:  # noqa: BLE001 (the tester only refuses with a ValueError)
                self.fail(f"{type(err).__name__} instead of a refusal")
        self.fail("the file was not refused")

    def test_wrong_shape(self):
        got = self.refused("np.zeros((close.shape[0] - 1, close.shape[1]), dtype=bool)")
        self.same(got, "<file>: buy gave 7 days for 8")

    def test_not_yes_or_no(self):
        got = self.refused("np.zeros(close.shape)")
        self.same(got, "<file>: buy gave numbers, not yes or no")
