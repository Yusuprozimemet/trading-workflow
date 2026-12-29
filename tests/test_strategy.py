import datetime
import importlib.util
import pathlib
import tempfile
import unittest
from decimal import Decimal

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "pass_mark_dip", ROOT / "checks" / "pass_mark_dip.py"
)
reference = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference)

# the twenty closes of C02.3
# fmt: off
TWENTY = [
    44.34, 44.09, 44.15, 43.61, 44.33, 44.83, 45.10, 45.42, 45.84, 46.08,
    45.89, 46.03, 45.61, 46.28, 46.28, 46.00, 46.03, 46.41, 46.22, 45.64,
]
# fmt: on

BBRSI_SETTINGS = {
    "band_days": 20,
    "band_width": 2.0,
    "rsi_days": 14,
    "rsi_buy": 30,
    "rsi_sell": 70,
}
LISTED_SETTINGS = {"buy": [[1, 1], [5, 1], [4, 2]], "sell": [[3, 1], [6, 1]]}

GOOD = """SETTINGS = {}

def indicators(close, settings):
    return {}

def buy(close, ind, settings):
    return None

def sell(close, ind, settings):
    return None
"""


class Helpers:
    def same(self, got, expected):
        self.assertTrue(got == expected, f"{got!r} != {expected!r}")

    def load_path(self, path):
        # fails on main: "No module named 'app.strategy'"
        from app.strategy import load

        return load(path)

    def write_and_load(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "strategy.py"
            path.write_bytes(text.encode("utf8"))
            try:
                return self.load_path(str(path))
            except ValueError as err:
                self.fail(str(err).replace(str(path), "<file>"))

    def refusal(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "strategy.py"
            path.write_bytes(text.encode("utf8"))
            try:
                self.load_path(str(path))
            except ValueError as err:
                return str(err).replace(str(path), "<file>")
            except Exception as err:  # noqa: BLE001 (the file was run, or load broke)
                self.fail(f"{type(err).__name__} instead of a refusal")
        self.fail("the file was not refused")

    def runner(self):
        if not (ROOT / "app" / "tester.py").exists():
            self.fail("there is no app/tester.py")
        from app.tester import run

        return run

    def bbrsi(self):
        if not (ROOT / "strategies" / "bbrsi.py").exists():
            self.fail("there is no strategies/bbrsi.py")
        return self.load_path("strategies/bbrsi.py")


class StrategyFileTest(Helpers, unittest.TestCase):
    def test_loads_the_three_parts(self):
        listed = self.load_path("tests/strategies/listed.py")
        self.same(listed.name, "tests/strategies/listed.py")
        self.same(listed.settings, LISTED_SETTINGS)
        self.same(listed.chart, [])
        self.assertTrue(callable(listed.indicators))
        self.assertTrue(callable(listed.buy))
        self.assertTrue(callable(listed.sell))

        s = self.load_path("strategies/bbrsi.py")
        self.same(s.name, "strategies/bbrsi.py")
        self.same(s.settings, BBRSI_SETTINGS)
        self.same(s.chart, ["lower", "upper"])
        closes = np.array(TWENTY).reshape(20, 1)
        self.same(sorted(s.indicators(closes, s.settings)), ["lower", "rsi", "upper"])

    def test_missing_part(self):
        no_sell = GOOD.replace("def sell(close, ind, settings):\n    return None\n", "")
        self.same(self.refusal(no_sell), "<file> has no sell")
        no_settings = GOOD.replace("SETTINGS = {}\n", "")
        self.same(self.refusal(no_settings), "<file> has no SETTINGS")
        neither = no_sell.replace("SETTINGS = {}\n", "")
        self.same(self.refusal(neither), "<file> has no SETTINGS")

    def test_refuses_other_imports(self):
        # the file's first line would write a file: it must not be run
        with tempfile.TemporaryDirectory() as folder:
            target = pathlib.Path(folder) / "written.txt"
            text = f"open({str(target)!r}, 'w').write('x')\nimport os\n" + GOOD
            path = pathlib.Path(folder) / "strategy.py"
            path.write_bytes(text.encode("utf8"))
            with self.assertRaises(ValueError):
                self.load_path(str(path))
            self.assertFalse(target.exists(), "the file was run")

        self.same(
            self.refusal("import os\n" + GOOD),
            "<file> imports os: a strategy file may import numpy and math only",
        )
        self.same(
            self.refusal("from pathlib import Path\n" + GOOD),
            "<file> imports pathlib: a strategy file may import numpy and math only",
        )
        self.same(
            self.write_and_load("import numpy\nimport math\n" + GOOD).settings, {}
        )
        self.same(self.write_and_load("import numpy.linalg\n" + GOOD).settings, {})
        for line in ("from math import sqrt", "from numpy.linalg import norm"):
            self.same(self.write_and_load(line + "\n" + GOOD).settings, {})
        self.same(
            self.refusal("from . import x\n" + GOOD),
            "<file> imports .: a strategy file may import numpy and math only",
        )

    def test_refuses_open(self):
        self.same(self.refusal('x = open("x")\n' + GOOD), "<file> uses open")
        for banned in ("eval", "exec", "compile", "__import__", "globals", "getattr"):
            got = self.refusal(f"x = {banned}\n" + GOOD)
            self.same(got, f"<file> uses {banned}")

    def test_first_fault_and_syntax(self):
        self.same(self.refusal('open("x")\nimport os\n' + GOOD), "<file> uses open")
        self.same(
            self.refusal('import os; open("x")\n' + GOOD),
            "<file> imports os: a strategy file may import numpy and math only",
        )
        self.same(
            self.refusal("SETTINGS = {}\n\ndef indicators(:\n"),
            "<file> does not parse: line 3",
        )


class BbrsiTest(Helpers, unittest.TestCase):
    def test_rsi_by_hand(self):
        s = self.bbrsi()
        ind = s.indicators(np.array(TWENTY).reshape(20, 1), s.settings)
        self.same(
            [round(float(x), 2) for x in ind["rsi"][14:, 0]],
            [70.46, 66.25, 66.48, 69.35, 66.29, 57.92],
        )
        self.assertTrue(
            np.isnan(ind["rsi"][:14, 0]).all(), "an RSI before the 15th day"
        )

        rising = np.array([100.0 + day for day in range(15)]).reshape(15, 1)
        rsi = s.indicators(rising, s.settings)["rsi"]
        self.same(float(rsi[14, 0]), 100.0)

        flat = np.full((15, 1), 100.0)
        rsi = s.indicators(flat, s.settings)["rsi"]
        self.same(float(rsi[14, 0]), 50.0)

    def test_bands_by_hand(self):
        s = self.bbrsi()
        ind = s.indicators(np.array(TWENTY).reshape(20, 1), s.settings)
        self.same(round(float(ind["lower"][19, 0]), 4), 43.7027)
        self.same(round(float(ind["upper"][19, 0]), 4), 47.1153)
        self.assertTrue(np.isnan(ind["lower"][:19]).all(), "a band before the 20th day")
        self.assertTrue(np.isnan(ind["upper"][:19]).all(), "a band before the 20th day")

    def test_decisions_same_as_the_reference(self):
        s = self.bbrsi()
        from app.prices import invent

        expected = {"random": (607, 5786), "dip": (1245, 4115)}
        for kind in ("random", "dip"):
            close = invent(1, kind).closes
            ref_buy, ref_sell = reference.signals(close, 20, 2.0, 30)
            ind = s.indicators(close, s.settings)
            buy = s.buy(close, ind, s.settings)
            sell = s.sell(close, ind, s.settings)
            self.assertTrue(
                np.array_equal(buy, ref_buy),
                f"{kind}: {int(np.sum(buy != ref_buy))} buy cells differ from the reference",
            )
            self.assertTrue(
                np.array_equal(sell, ref_sell),
                f"{kind}: {int(np.sum(sell != ref_sell))} sell cells differ from the reference",
            )
            self.same((int(buy.sum()), int(sell.sum())), expected[kind])

    def test_trades_on_invented_prices(self):
        run = self.runner()
        s = self.bbrsi()
        from app.prices import invent

        whole = {"random": 231, "dip": 351}
        from_november = {"random": 44, "dip": 76}
        for kind in ("random", "dip"):
            prices = invent(1, kind)
            got = len(run(s, prices).trades)
            self.assertTrue(got == whole[kind], f"{kind}: {got!r} != {whole[kind]!r}")
            got = len(run(s, prices, first=datetime.date(2024, 11, 1)).trades)
            expected = from_november[kind]
            self.assertTrue(
                got == expected, f"{kind} from 2024-11-01: {got!r} != {expected!r}"
            )
        text = (ROOT / "app" / "tester.py").read_text(encoding="utf8")
        for word in ("bbrsi", "listed", "strategies/"):
            self.assertFalse(word in text, f"app/tester.py names {word!r}")

    def test_every_trade_adds_up(self):
        run = self.runner()
        s = self.bbrsi()
        from app.prices import invent

        prices = {kind: invent(1, kind) for kind in ("random", "dip")}
        november = datetime.date(2024, 11, 1)
        for kind, first in (
            ("random", None),
            ("random", november),
            ("dip", None),
            ("dip", november),
        ):
            days = prices[kind].days
            index = {day: number for number, day in enumerate(days)}
            for trade in run(s, prices[kind], first=first).trades:
                where = f"{kind} from {first}: {trade.share} decided {trade.decided}"
                self.assertIn(trade.decided, index, f"{where}, not a day of the prices")
                self.assertIn(
                    trade.bought, index, f"{where}, bought {trade.bought}, not a day"
                )
                self.assertTrue(
                    index[trade.bought] == index[trade.decided] + 1,
                    f"{where}, bought {trade.bought} is not the day after",
                )
                self.assertTrue(
                    trade.sold > trade.bought, f"{where}, sold {trade.sold} not after"
                )
                self.assertTrue(
                    trade.amount == Decimal("1000.00"),
                    f"{where}, amount {trade.amount!r}",
                )
                expected = (
                    trade.proceeds
                    - Decimal("1000.00")
                    - trade.cost_bought
                    - trade.cost_sold
                )
                self.assertTrue(
                    trade.profit == expected,
                    f"{where}, profit {trade.profit!r} != {expected!r}",
                )
