"""Day 13: a strategy's PANEL, the pairs gap as indicators, a short sale's marks, and a pairs idea's drawings served (C13.7)."""

import datetime
import http.client
import json
import pathlib
import re
import shutil
import tempfile
import threading
import unittest
import xml.etree.ElementTree as ET

import numpy as np

from app import chart, figure, ideas, page, prices
from app.chart import svg
from app.pair_prices import invent_pairs
from app.prices import SHARES
from app.strategy import load
from app.tester import run
from tests.test_chart import NAME, _get, _make_home
from tests.test_pairs_rule import AAA_CLOSES, prices_of
from tests.test_reading import _span
from tests.test_tester import TesterHelpers

ROOT = pathlib.Path(__file__).resolve().parent.parent
LISTED_SHORT = ROOT / "tests" / "strategies" / "listed_short.py"
PAIRS = ROOT / "strategies" / "pairs.py"
SVG = "{http://www.w3.org/2000/svg}"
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


def panels(root):
    return [e for e in root.iter() if e.get("class") == "panel"]


def points(line):
    """The points of a polyline as (x, y) floats."""
    pairs = line.get("points").split()
    return [tuple(float(v) for v in pair.split(",")) for pair in pairs]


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


class PanelTest(unittest.TestCase):
    def test_no_panel_without_the_name(self):
        # BBRSI with no PANEL, drawn as tests/test_reading.py draws BBRSI, but without the ten times;
        # tests/test_rsi_panel.py imports this module, so its import is inside the test
        from tests.test_rsi_panel import bbrsi_copy

        invented = prices.invent(5000, "dip")
        with tempfile.TemporaryDirectory() as tmp:
            bbrsi = load(bbrsi_copy(tmp, panel=False))
        result = run(bbrsi, invented, bbrsi.settings).to_dict()
        root = ET.fromstring(
            figure.framed(invented, bbrsi, bbrsi.settings, result, "S01", "final")
        )
        self.assertEqual(
            [e.get("class") for e in panels(root)],
            [],
            "a drawing with no PANEL has a panel",
        )
        self.assertEqual(root.get("viewBox"), "0 0 640 320")

    @classmethod
    def setUpClass(cls):
        # the two scenes are built once: the run of 2869 days is the slow part
        pairs = load(PAIRS)
        hand = prices_of(["AAA", "BBB"], [[a, 100.00] for a in AAA_CLOSES])
        settings = {"days": 3, "wide": 1.0}
        result = run(pairs, hand, settings).to_dict()
        cls.hand = (pairs, hand, settings, result)
        cls.hand_text = figure.framed(hand, pairs, settings, result, "AAA", "final")
        invented = invent_pairs(5000, "good")
        result = run(pairs, invented, pairs.settings).to_dict()
        cls.good = (pairs, invented, result)
        cls.good_texts = {
            share: figure.framed(
                invented, pairs, pairs.settings, result, share, "final"
            )
            for share in ("S01", "S02")
        }

    def test_the_four_lines(self):
        pairs, hand, settings, _ = self.hand
        root = ET.fromstring(self.hand_text)
        found = panels(root)
        self.assertTrue(found, "no drawing has a panel")
        self.assertEqual(len(found), 1)
        panel = found[0]

        self.assertEqual(root.get("viewBox"), "0 0 640 480")
        ground = [e for e in root.iter() if e.get("class") == "ground"]
        self.assertEqual(len(ground), 1)
        self.assertEqual(ground[0].get("height"), "480")

        expected = {
            "x": "90",
            "y": "300",
            "width": "500",
            "height": "120",
            "viewBox": "0 0 7 400",
            "preserveAspectRatio": "none",
            "overflow": "visible",
        }
        self.assertEqual({k: panel.get(k) for k in expected}, expected)

        lines = panel.findall(f"{SVG}polyline")
        self.assertEqual(
            [line.get("class") for line in lines], ["gap", "average", "upper", "lower"]
        )
        self.assertEqual([len(points(line)) for line in lines], [8, 6, 6, 6])

        ind = pairs.indicators(hand.closes, settings)
        rows = np.array(
            [ind[name][:, 0] for name in ("gap", "average", "upper", "lower")]
        )
        values = rows[~np.isnan(rows)]
        high, low = values.max(), values.min()
        colours = chart.colours(pairs)
        for line in lines:
            name = line.get("class")
            self.assertEqual(line.get("stroke"), colours[name], name)
            for x, y in points(line):
                k = int(x)
                with self.subTest(line=name, day=k):
                    self.assertEqual(x, float(k))
                    v = ind[name][k, 0]
                    self.assertLessEqual(abs(y - 400 * (high - v) / (high - low)), 0.01)
        self.assertEqual(len({line.get("stroke") for line in lines}), 4)

    def test_a_mark_for_every_trade(self):
        _, _, result = self.good
        for share in ("S01", "S02"):
            with self.subTest(share=share):
                root = ET.fromstring(self.good_texts[share])
                found = panels(root)
                self.assertTrue(found, "no drawing has a panel")
                panel = found[0]
                entries = [
                    c for c in panel.iter(f"{SVG}circle") if c.get("class") == "entry"
                ]
                exits = [
                    c for c in panel.iter(f"{SVG}circle") if c.get("class") == "exit"
                ]
                trades = [t for t in result["trades"] if t["share"] == share]
                self.assertEqual(len(entries), len(trades))
                self.assertEqual(len(exits), len(trades))

                marks = sorted(entries + exits, key=lambda c: float(c.get("cx")))
                self.assertEqual(
                    [c.get("class") for c in marks], ["entry", "exit"] * len(trades)
                )

                gap = [
                    line
                    for line in panel.findall(f"{SVG}polyline")
                    if line.get("class") == "gap"
                ]
                self.assertEqual(len(gap), 1)
                at = dict(points(gap[0]))
                for mark in marks:
                    cx = float(mark.get("cx"))
                    self.assertIn(cx, at)
                    self.assertLessEqual(abs(float(mark.get("cy")) - at[cx]), 1.0)

                opened = [
                    t["sold"] if t.get("side") == "short" else t["bought"]
                    for t in trades
                ]
                closed = [
                    t["bought"] if t.get("side") == "short" else t["sold"]
                    for t in trades
                ]
                self.assertEqual(
                    [
                        e.get("data-day")
                        for e in sorted(entries, key=lambda c: float(c.get("cx")))
                    ],
                    sorted(opened),
                )
                self.assertEqual(
                    [
                        x.get("data-day")
                        for x in sorted(exits, key=lambda c: float(c.get("cx")))
                    ],
                    sorted(closed),
                )

    def test_the_legend_and_the_levels(self):
        pairs, invented, result = self.good
        root = ET.fromstring(self.good_texts["S01"])
        levels = [t for t in root.iter(f"{SVG}text") if t.get("class") == "level"]
        self.assertTrue(levels, "no drawing has a level text")

        index = {day.isoformat(): number for number, day in enumerate(invented.days)}
        rows = [index[day["day"]] for day in result["days"]]
        column = invented.shares.index("S01")
        ind = pairs.indicators(invented.closes, pairs.settings)
        values = np.array([ind[name][:, column][rows] for name in pairs.panel])
        values = values[~np.isnan(values)]
        high, low = values.max(), values.min()
        self.assertEqual(len(levels), 2)
        self.assertEqual(
            [(t.text, t.get("y")) for t in levels],
            [(f"{high:.4f}", "300"), (f"{low:.4f}", "420")],
        )
        for level in levels:
            self.assertEqual(level.get("x"), "84")
            self.assertEqual(level.get("text-anchor"), "end")

        legend = [t for t in root.iter(f"{SVG}text") if t.get("class") == "legend"]
        self.assertEqual(
            [t.text for t in legend],
            ["price", "entry", "exit", "gap", "average", "upper", "lower"],
        )
        self.assertEqual([t.get("y") for t in legend], ["445"] * 3 + ["467"] * 4)

        for text in root.iter(f"{SVG}text"):
            first, last = _span(text)
            self.assertGreaterEqual(first, 0, text.text)
            self.assertLessEqual(last, 640, text.text)


class PairsDrawingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.tmp = pathlib.Path(tmp.name)
        cls.home = cls.tmp / "home"
        cls.home.mkdir()
        cls.folder = cls.tmp / "prices"
        card = {
            "name": "pairs-idea",
            "kind": "pairs",
            "rule": "trade the gap back",
            "reason": "an invented reason",
            "strategy": str(PAIRS),
            "settings": load(PAIRS).settings,
            "shares": list(SHARES),
        }
        card_file = cls.tmp / "pairs-idea.json"
        card_file.write_bytes(json.dumps(card).encode("utf8"))
        today = datetime.date(2026, 12, 30)
        p = invent_pairs(5000, "good")
        ideas.propose(cls.home, card_file, today)
        ideas.approve(cls.home, "pairs-idea", today)
        ideas.try_older(cls.home, "pairs-idea", p, today)
        ideas.lock(cls.home, "pairs-idea", p, today)
        ideas.final(cls.home, "pairs-idea", p, today)
        prices.save(p, cls.folder)

    def _serve(self, folder):
        the_server = page.server(self.home, 0, prices=str(folder))
        thread = threading.Thread(target=the_server.serve_forever, daemon=True)
        thread.start()

        def stop():
            the_server.shutdown()
            the_server.server_close()
            thread.join(10)

        self.addCleanup(stop)
        return the_server.server_address[1]

    def _get(self, port, path):
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
        conn.request("GET", path, headers={"Host": f"127.0.0.1:{port}"})
        response = conn.getresponse()
        body = response.read().decode("utf-8")
        kind = response.getheader("Content-Type", "").split(";")[0]
        conn.close()
        return response.status, kind, body

    def test_every_share_of_a_pairs_idea(self):
        port = self._serve(self.folder)
        gaps = {}
        for share in SHARES:
            path = f"/idea/pairs-idea/final/{share}.svg"
            status, kind, body = self._get(port, path)
            self.assertTrue(
                status == 200 and kind == "image/svg+xml",
                f"the drawing {share} answers {status}: {body[:200]}",
            )
            root = ET.fromstring(body)
            self.assertEqual(len(panels(root)), 1, f"{share} has no panel")
            self.assertTrue("<script" not in body, f"{share} has a script")
            self.assertEqual(body.count("http://"), 1, f"{share} has no one link")
            gap = [e for e in root.iter(SVG + "polyline") if e.get("class") == "gap"]
            self.assertEqual(len(gap), 1, f"{share} has no one gap line")
            gaps[share] = points(gap[0])
        for first, second in zip(SHARES[::2], SHARES[1::2]):
            self.assertTrue(
                gaps[first] == gaps[second],
                f"{first} and {second} are not drawn with the same gap",
            )
        self.assertTrue(
            gaps[SHARES[0]] != gaps[SHARES[2]], "two pairs have the same gap"
        )
        self.assertTrue(
            gaps[SHARES[1]] != gaps[SHARES[3]], "two pairs have the same gap"
        )

    def test_a_missing_partner(self):
        copy = self.tmp / "copy-without-s02"
        shutil.copytree(self.folder, copy)
        (copy / "S02.csv").unlink()
        port = self._serve(copy)
        for share in ("S01", "S02"):
            path = f"/idea/pairs-idea/final/{share}.svg"
            try:
                status, _, body = self._get(port, path)
            except (ConnectionError, http.client.HTTPException) as error:
                self.fail(
                    f"the drawing {share} answers nothing: {type(error).__name__}"
                )
            self.assertTrue(
                status == 404, f"the drawing {share} answers {status}: {body[:200]}"
            )
        port = self._serve(self.folder)
        path = "/idea/pairs-idea/final/S01.svg"
        status, _, body = self._get(port, path)
        self.assertTrue(
            status == 200, f"the drawing S01 answers {status}: {body[:200]}"
        )


class DipDrawingTest(unittest.TestCase):
    """In scope: a strategy with no PANEL loads the one share drawn, so another share's file is not needed."""

    def test_a_dip_drawing_without_another_share(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = pathlib.Path(tmp.name)
        folder = base / "prices"
        _make_home(base / "home", base / "new-idea.json", folder)
        (folder / "S02.csv").unlink()
        the_server = page.server(base / "home", 0, prices=str(folder))
        thread = threading.Thread(target=the_server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join, 10)
        self.addCleanup(the_server.server_close)
        self.addCleanup(the_server.shutdown)
        port = the_server.server_address[1]
        status, _, body = _get(port, f"/idea/{NAME}/final/S01.svg")
        self.assertTrue(
            status == 200, f"a dip drawing answers {status} without S02: {body[:200]}"
        )
