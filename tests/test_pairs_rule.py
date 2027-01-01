import datetime
import pathlib
import unittest
from decimal import Decimal as D

import numpy as np

from app.future import uses_the_future
from app.pair_prices import invent_pairs
from app.prices import Prices, weekdays
from app.strategy import load
from app.tester import run

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAIRS_FILE = ROOT / "strategies" / "pairs.py"
HAND_DAYS = weekdays(datetime.date(2024, 1, 2), datetime.date(2024, 1, 11))
AAA_CLOSES = [100.00, 100.00, 100.00, 110.00, 110.00, 100.00, 105.00, 105.00]


def prices_of(shares, rows):
    return Prices(
        seed=None,
        kind="folder",
        days=list(HAND_DAYS),
        shares=list(shares),
        closes=np.array(rows, dtype=np.float64),
        falls={share: [] for share in shares},
    )


class PairsRuleTest(unittest.TestCase):
    def same(self, got, expected):
        self.assertTrue(got == expected, f"{got!r} != {expected!r}")

    def pairs(self):
        self.assertTrue(PAIRS_FILE.exists(), "there is no strategies/pairs.py")
        return load(PAIRS_FILE)

    def test_dear_and_cheap(self):
        strategy = self.pairs()
        rows = [[a, 100.00] for a in AAA_CLOSES]
        closes = prices_of(["AAA", "BBB"], rows).closes
        settings = {"days": 3, "wide": 1.0}
        ind = strategy.indicators(closes, settings)
        decisions = {
            name: np.asarray(getattr(strategy, name)(closes, ind, settings))
            for name in ("buy", "sell", "short", "cover")
        }
        # columns: 0 is AAA, 1 is BBB; row is day - 1
        for day in (1, 2):
            for name in ("buy", "sell", "short", "cover"):
                for share in (0, 1):
                    got = bool(decisions[name][day - 1, share])
                    self.same(got, False)
        for share in (0, 1):
            self.same(bool(decisions["sell"][2, share]), True)
            self.same(bool(decisions["cover"][2, share]), True)
            self.same(bool(decisions["buy"][2, share]), False)
            self.same(bool(decisions["short"][2, share]), False)
        self.same(bool(decisions["short"][3, 0]), True)
        self.same(bool(decisions["buy"][3, 1]), True)
        self.same(bool(decisions["buy"][3, 0]), False)
        self.same(bool(decisions["short"][3, 1]), False)
        self.same(bool(decisions["cover"][5, 0]), True)
        self.same(bool(decisions["sell"][5, 1]), True)
        # a wider band: day 4's gap is 1.15 deviations above, not 1.2
        wider = {"days": 3, "wide": 1.2}
        ind = strategy.indicators(closes, wider)
        short = np.asarray(strategy.short(closes, ind, wider))
        self.same(bool(short[3, 0]), False)
        self.same(self.pairs().settings, {"days": 60, "wide": 2.0})

    def test_an_odd_number_of_shares(self):
        strategy = self.pairs()
        prices = prices_of(["AAA", "BBB", "CCC"], np.full((8, 3), 100.00))
        with self.assertRaises(ValueError) as caught:
            run(strategy, prices)
        self.assertEqual(
            str(caught.exception), "pairs needs an even number of shares, not 3"
        )

    def test_the_hand_pair(self):
        strategy = self.pairs()
        rows = [[a, 100.00] for a in AAA_CLOSES]
        result = run(
            strategy, prices_of(["AAA", "BBB"], rows), settings={"days": 3, "wide": 1.0}
        )
        self.assertEqual(len(result.trades), 2)
        aaa = {
            "share": "AAA",
            "side": "short",
            "decided": datetime.date(2024, 1, 5),
            "sold": datetime.date(2024, 1, 8),
            "sold_at": D("110.00"),
            "bought": datetime.date(2024, 1, 10),
            "bought_at": D("105.00"),
            "shares": D(1000) / D("110.00"),
            "proceeds": D("1000.00"),
            "amount": D("954.55"),
            "cost_sold": D("1.00"),
            "cost_bought": D("0.95"),
            "borrow": D("0.15"),
            "profit": D("43.35"),
            "at_end": False,
        }
        bbb = {
            "share": "BBB",
            "side": "long",
            "decided": datetime.date(2024, 1, 5),
            "bought": datetime.date(2024, 1, 8),
            "bought_at": D("100.00"),
            "sold": datetime.date(2024, 1, 10),
            "sold_at": D("100.00"),
            "shares": D(10),
            "amount": D("1000.00"),
            "proceeds": D("1000.00"),
            "cost_bought": D("1.00"),
            "cost_sold": D("1.00"),
            "borrow": D("0.00"),
            "profit": D("-2.00"),
            "at_end": False,
        }
        for trade, expected in ((result.trades[0], aaa), (result.trades[1], bbb)):
            for name, value in expected.items():
                self.assertIn(name, trade._fields, f"a trade has no field {name}")
                got = getattr(trade, name)
                self.assertTrue(
                    got == value, f"{expected['share']} {name}: {got!r} != {value!r}"
                )
        self.same(result.profit, D("41.35"))

    def test_both_shares_are_traded(self):
        strategy = self.pairs()
        prices = invent_pairs(1, "good")
        result = run(strategy, prices)
        shorts = [t for t in result.trades if t.side == "short"]
        longs = [t for t in result.trades if t.side == "long"]
        self.assertTrue(shorts, "there is no short sale, so the test is empty")
        for trade in result.trades:
            self.assertIn(trade.side, ("long", "short"))
        for trade in longs:
            self.same(trade.amount, D("1000.00"))
        for trade in shorts:
            self.same(trade.proceeds, D("1000.00"))
        self.same(len(longs), len(shorts))
        # a short opens on the day it was sold and closes on the day it was bought back;
        # a long the other way round
        for short in shorts:
            i = prices.shares.index(short.share)
            partner = prices.shares[i ^ 1]
            matches = [
                t
                for t in longs
                if t.share == partner
                and t.decided == short.decided
                and t.bought == short.sold
                and t.sold == short.bought
            ]
            self.assertTrue(
                len(matches) == 1,
                f"{short.share} decided {short.decided}: {len(matches)} longs match",
            )

    def test_part_shares(self):
        strategy = self.pairs()
        aaa = [2500.00, 2500.00, 2500.00, 2400.00, 2500.00, 2500.00, 2500.00, 2500.00]
        rows = [[a, 3.00] for a in aaa]
        result = run(
            strategy, prices_of(["AAA", "BBB"], rows), settings={"days": 3, "wide": 1.0}
        )
        self.assertEqual(len(result.trades), 2)
        trades = {t.share: t for t in result.trades}
        self.assertIn("AAA", trades)
        self.assertIn("BBB", trades)
        long_trade = trades["AAA"]
        self.same(long_trade.side, "long")
        self.same(long_trade.shares, D("0.4"))
        self.same(long_trade.amount, D("1000.00"))
        short_trade = trades["BBB"]
        self.same(short_trade.side, "short")
        self.same(short_trade.shares, D(1000) / D("3.00"))
        self.same(short_trade.proceeds, D("1000.00"))
        self.assertTrue(
            short_trade.shares != short_trade.shares.to_integral_value(),
            "the short's shares were rounded to a whole",
        )

    def test_it_reads_no_future(self):
        strategy = self.pairs()
        for seed in (1, 2, 3):
            with self.subTest(seed=seed):
                self.assertIsNone(
                    uses_the_future(strategy, invent_pairs(seed, "random"))
                )


if __name__ == "__main__":
    unittest.main()
