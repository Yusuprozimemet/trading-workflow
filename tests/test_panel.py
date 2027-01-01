"""Day 13, C13.1-C13.3 and C13.10 (Track A): a strategy's PANEL, the pairs gap as indicators, a short sale's marks."""

import datetime
import pathlib
import re
import tempfile
import unittest

import numpy as np

from app.chart import svg
from app.strategy import load
from app.tester import run
from tests.test_tester import TesterHelpers

ROOT = pathlib.Path(__file__).resolve().parent.parent
LISTED_SHORT = ROOT / "tests" / "strategies" / "listed_short.py"
PAIRS = ROOT / "strategies" / "pairs.py"
# a strategy file with no PANEL, as tests/test_short_sale.py writes it
BASE = """import numpy as np

SETTINGS = {}


def indicators(close, settings):
    return {}


def buy(close, ind, settings):
    return np.zeros(close.shape, dtype=bool)


def sell(close, ind, settings):
    return np.zeros(close.shape, dtype=bool)
"""
# the closes of Day 10's hand trade, as tests/test_short_sale.py has them
CLOSES = [
    [50.00, 10.00],
    [50.00, 10.00],
    [40.00, 10.00],
    [44.00, 10.00],
    [50.00, 10.00],
    [50.00, 10.00],
]


def hand_days():
    return [datetime.date(2024, 1, d) for d in (2, 3, 4, 5, 8, 9)]


def marks(text):
    """The attributes of each mark of a drawing by its kind; a kind that is not drawn has none."""
    found = {}
    for kind in ("entry", "exit"):
        tags = re.findall(rf'<circle class="{kind}"[^>]*/>', text)
        found[kind] = dict(re.findall(r' ([\w-]+)="([^"]*)"', tags[0])) if tags else {}
    return found


class PanelFileTest(unittest.TestCase):
    def test_the_panel_of_a_file(self):
        for name in (
            "strategies/bbrsi.py",
            "strategies/macd.py",
            "tests/strategies/listed.py",
        ):
            strategy = load(ROOT / name)
            self.assertTrue(hasattr(strategy, "panel"), "a Strategy has no panel")
            self.assertEqual(strategy.panel, [], name)
        pairs = load(PAIRS)
        self.assertTrue(hasattr(pairs, "panel"), "a Strategy has no panel")
        self.assertEqual(pairs.panel, ["gap", "average", "upper", "lower"])

    def test_a_panel_that_is_no_list(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = pathlib.Path(directory.name) / "panel.py"
        path.write_bytes(BASE.encode("utf8"))
        strategy = load(path)
        self.assertTrue(hasattr(strategy, "panel"), "a Strategy has no panel")
        self.assertEqual(strategy.panel, [])

        # a text, and a list that holds something other than a text
        for panel in ('"gap"', "[1]"):
            path.write_bytes((BASE + f"PANEL = {panel}\n").encode("utf8"))
            with self.assertRaises(ValueError, msg=f"PANEL = {panel}") as caught:
                load(path)
            self.assertEqual(
                str(caught.exception).replace(str(path), "<file>"),
                "<file>: PANEL must be a list of names",
            )


class GapIndicatorsTest(unittest.TestCase):
    def test_the_hand_pair(self):
        # Day 11's hand pair: the first share stays at 100 and the second goes to 110 and back
        closes = [[a, 100.00] for a in [100, 100, 100, 110, 110, 100, 105, 105]]
        settings = {"days": 3, "wide": 1.0}
        ind = load(PAIRS).indicators(np.array(closes), settings)
        self.assertTrue("upper" in ind, "indicators gives no upper")
        for name in ("gap", "average", "upper", "lower"):
            self.assertIn(name, ind, f"indicators gives no {name}")
        for column in (0, 1):
            for name, text in (
                ("gap", "0.0953"),
                ("average", "0.0318"),
                ("upper", "0.0868"),
                ("lower", "-0.0233"),
            ):
                self.assertEqual(
                    f"{ind[name][3, column]:.4f}", text, f"{name} on day 4"
                )
        for name in ("average", "upper", "lower"):
            self.assertTrue(np.isnan(ind[name][:2]).all(), f"{name} before its window")


class ShortMarksTest(TesterHelpers, unittest.TestCase):
    def scene(self):
        # Day 10's hand trade: the listed strategy, the prices it ran on and its record
        strategy = load(LISTED_SHORT)
        prices = self.prices(hand_days(), CLOSES, ("AAA", "BBB"))
        record = run(strategy, prices).to_dict()
        self.assertEqual(len(record["trades"]), 1)
        self.assertIn("side", record["trades"][0])
        self.assertEqual(record["trades"][0]["side"], "short")
        return strategy, prices, record

    def test_a_short_sale_opens_where_it_was_sold(self):
        strategy, prices, record = self.scene()
        found = marks(svg(prices, strategy, strategy.settings, record, "AAA"))
        self.assertIn("cx", found["entry"])
        entry = found["entry"]["cx"]
        self.assertTrue(entry == "1.00", f"the entry mark is at cx {entry}")
        self.assertEqual(found["entry"]["data-day"], "2024-01-03")
        self.assertIn("cx", found["exit"])
        self.assertEqual(found["exit"]["cx"], "4.00")
        self.assertEqual(found["exit"]["data-day"], "2024-01-08")

        # the exit's close is the record's bought_at, and the entry's the record's sold_at
        record["trades"][0]["bought_at"] = "55.00"
        found = marks(svg(prices, strategy, strategy.settings, record, "AAA"))
        self.assertIn("data-close", found["exit"])
        self.assertEqual(found["exit"]["data-close"], "55.00")
        self.assertEqual(found["entry"]["data-close"], "50.00")

    def test_a_record_without_sides(self):
        # a record from before the side was written: the marks stay where they were
        strategy, prices, record = self.scene()
        del record["trades"][0]["side"]
        drawing = svg(prices, strategy, strategy.settings, record, "AAA")
        found = marks(drawing)
        self.assertIn("cx", found["entry"])
        self.assertEqual(found["entry"]["cx"], "4.00")
        self.assertIn("cx", found["exit"])
        self.assertEqual(found["exit"]["cx"], "1.00")
