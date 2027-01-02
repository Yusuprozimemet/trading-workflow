"""Day 15: LEVELS, the levels in the data, a dip idea drawn from one file, the levels drawn, and BBRSI's panel and small drawing (C15.1-C15.6)."""

import json
import pathlib
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET

from app import figure, ideas, prices
from app.figure import PANEL_TOP
from app.points import points
from app.strategy import load
from app.tester import run
from tests import test_chart
from tests.test_chart import NAME, TODAY, _get
from tests.test_figure import _serve, _texts
from tests.test_pairs_rule import AAA_CLOSES, prices_of
from tests.test_panel import PAIRS, SVG, panels
from tests.test_reading import _span

ROOT = pathlib.Path(__file__).resolve().parent.parent
BBRSI = ROOT / "strategies" / "bbrsi.py"


def bbrsi_copy(directory, panel=True, settings_line=None):
    # a copy of bbrsi.py with its PANEL and LEVELS lines set here, so each test says what it changes
    text = BBRSI.read_text(encoding="utf8")
    lines = [
        line
        for line in text.splitlines(keepends=True)
        if not line.startswith(("PANEL =", "LEVELS ="))
    ]
    if panel:
        at = next(i for i, line in enumerate(lines) if line.startswith("CHART ="))
        lines[at + 1 : at + 1] = [
            'PANEL = ["rsi"]\n',
            'LEVELS = ["rsi_buy", "rsi_sell"]\n',
        ]
    text = "".join(lines)
    if settings_line is not None:
        assert text.count('"rsi_buy": 30,') == 1
        text = text.replace('"rsi_buy": 30,', settings_line)
    path = pathlib.Path(directory) / "bbrsi_copy.py"
    path.write_bytes(text.encode("utf8"))
    return path


class LevelsTest(unittest.TestCase):
    def test_the_levels_of_a_file(self):
        for path in [
            ROOT / "strategies" / "pairs.py",
            ROOT / "strategies" / "macd.py",
            ROOT / "tests" / "strategies" / "listed.py",
        ]:
            with self.subTest(file=path.name):
                s = load(path)
                self.assertTrue(hasattr(s, "levels"), "a Strategy has no levels")
                self.assertEqual(s.levels, [], path.name)
        with tempfile.TemporaryDirectory() as tmp:
            s = load(bbrsi_copy(tmp))
            self.assertTrue(hasattr(s, "levels"), "a Strategy has no levels")
            self.assertEqual(s.levels, ["rsi_buy", "rsi_sell"])

    def test_levels_that_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = bbrsi_copy(tmp)
            self.assertTrue(hasattr(load(path), "levels"), "a Strategy has no levels")
            plain = path.read_bytes().decode("utf8")
            levels = 'LEVELS = ["rsi_buy", "rsi_sell"]'
            # each case: its label, the file's text, the refusal's sentence
            cases = [
                (
                    'LEVELS = "rsi_buy"',
                    plain.replace(levels, 'LEVELS = "rsi_buy"'),
                    "<file>: LEVELS must be a list of names",
                ),
                (
                    "LEVELS = [30]",
                    plain.replace(levels, "LEVELS = [30]"),
                    "<file>: LEVELS must be a list of names",
                ),
                (
                    'LEVELS = ["rsi_low"]',
                    plain.replace(levels, 'LEVELS = ["rsi_low"]'),
                    "<file>: LEVELS names rsi_low, which is no setting",
                ),
                (
                    "LEVELS with no PANEL",
                    bbrsi_copy(tmp, panel=False).read_bytes().decode("utf8")
                    + levels
                    + "\n",
                    "<file>: LEVELS needs a PANEL",
                ),
            ]
            for source in ['"30"', "[30]", "None", "True", 'float("inf")']:
                line = '"rsi_buy": ' + source + ","
                text = bbrsi_copy(tmp, settings_line=line).read_bytes().decode("utf8")
                want = "<file>: LEVELS names rsi_buy, which is no number"
                cases.append((f"rsi_buy {source}", text, want))
            for label, text, want in cases:
                with self.subTest(case=label):
                    path.write_bytes(text.encode("utf8"))
                    with self.assertRaises(ValueError, msg=label) as caught:
                        load(path)
                    self.assertEqual(
                        str(caught.exception).replace(str(path), "<file>"), want
                    )

    def test_the_levels_are_the_tests_settings(self):
        invented = prices.invent(5000, "dip")
        with tempfile.TemporaryDirectory() as tmp:
            copy = load(bbrsi_copy(tmp))
            result = run(copy, invented, copy.settings).to_dict()
            data = points(invented, copy, copy.settings, result, "S01")
            self.assertTrue("levels" in data, "no data has levels")
            self.assertEqual(
                data["levels"],
                [
                    {"name": "rsi_buy", "value": 30.0},
                    {"name": "rsi_sell", "value": 70.0},
                ],
            )
            settings = {**copy.settings, "rsi_buy": 35}
            result35 = run(copy, invented, settings).to_dict()
            data35 = points(invented, copy, settings, result35, "S01")
            self.assertTrue("levels" in data35, "no data has levels")
            self.assertEqual(
                data35["levels"],
                [
                    {"name": "rsi_buy", "value": 35.0},
                    {"name": "rsi_sell", "value": 70.0},
                ],
            )
        listed = load(ROOT / "tests" / "strategies" / "listed.py")
        result = run(listed, invented, listed.settings).to_dict()
        data = points(invented, listed, listed.settings, result, "S01")
        self.assertFalse(
            "levels" in data, "a strategy with no levels has levels in its data"
        )

    def test_a_dip_idea_needs_one_file(self):
        # the folder outlives the server: cleanups run last in, first out
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        tmp = pathlib.Path(directory.name)
        home = tmp / "home"
        home.mkdir()
        folder = tmp / "prices"
        folder.mkdir()
        strategy = bbrsi_copy(tmp)
        card = {
            "name": NAME,
            "kind": "dip",
            "rule": "buy when the price falls below the lower band",
            "reason": "an invented reason",
            "strategy": str(strategy),
            "settings": load(strategy).settings,
            "shares": ["S01", "S02"],
        }
        card_file = tmp / "new-idea.json"
        card_file.write_bytes(json.dumps(card).encode("utf8"))
        p = prices.invent(5000, "dip")
        ideas.propose(home, card_file, TODAY)
        ideas.approve(home, NAME, TODAY)
        ideas.try_older(home, NAME, p, TODAY)
        ideas.lock(home, NAME, p, TODAY)
        ideas.final(home, NAME, p, TODAY)
        prices.save(p, folder)
        (folder / "S02.csv").unlink()
        port = _serve(self, str(home), str(folder))
        statuses = [
            _get(port, f"/idea/{NAME}/final/S01.svg")[0],
            _get(port, f"/chart/{NAME}/final/S01.json")[0],
        ]
        self.assertTrue(
            statuses == [200, 200], f"the drawing and the data answer {statuses}"
        )

    def test_the_limits_in_the_small_drawing(self):
        invented = prices.invent(5000, "dip")
        with tempfile.TemporaryDirectory() as tmp:
            copy = load(bbrsi_copy(tmp))
            root, count = _small_drawing(invented, copy, copy.settings)
            panel = panels(root)
            self.assertEqual(len(panel), 1)
            limits = [e for e in panel[0] if e.get("class") == "limit"]
            self.assertTrue(limits, "no drawing has a limit")
            self.assertEqual(len(limits), 2)
            for limit in limits:
                self.assertEqual(limit.tag, f"{SVG}line")
                self.assertEqual(float(limit.get("x1")), 0.0)
                self.assertEqual(float(limit.get("x2")), count - 1)
                self.assertEqual(limit.get("y1"), limit.get("y2"))
                self.assertEqual(limit.get("stroke"), "darkgray")
                self.assertTrue(limit.get("stroke-dasharray"))
                self.assertEqual(limit.get("vector-effect"), "non-scaling-stroke")
            # the limits come before the RSI, so the RSI is drawn over them
            kinds = [e.get("class") for e in panel[0]]
            self.assertLess(kinds.index("limit"), kinds.index("rsi"))
            values, _ = _limit_values(self, root)
            self.assertAlmostEqual(values[0], 30, delta=0.01)
            self.assertAlmostEqual(values[1], 70, delta=0.01)
            legend = [e.text for e in root.iter() if e.get("class") == "legend"]
            for name in ("rsi_buy", "rsi_sell", "limit"):
                self.assertNotIn(name, legend, "a level has a key in the legend")
            settings = {**copy.settings, "rsi_sell": 95}
            root, _ = _small_drawing(invented, copy, settings)
            values, upper = _limit_values(self, root)
            # the upper limit is placed at the test's 95 before its text is read
            self.assertAlmostEqual(values[1], 95, delta=0.01)
            self.assertEqual(upper, "95.0000", "the upper level text is not 95")
        pairs = load(PAIRS)
        hand = prices_of(["AAA", "BBB"], [[a, 100.00] for a in AAA_CLOSES])
        root, _ = _small_drawing(hand, pairs, {"days": 3, "wide": 1.0}, "AAA")
        self.assertEqual(len(panels(root)), 1)
        self.assertFalse(
            [e for e in root.iter() if e.get("class") == "limit"],
            "a drawing with no level has a limit",
        )


class BbrsiPanelTest(unittest.TestCase):
    def test_bbrsi_names_its_panel(self):
        bbrsi = load(BBRSI)
        self.assertEqual(bbrsi.panel, ["rsi"])
        self.assertEqual(bbrsi.levels, ["rsi_buy", "rsi_sell"])

    def test_the_small_drawing_of_bbrsi(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        tmp_path = pathlib.Path(tmp.name)
        home = tmp_path / "home"
        folder = tmp_path / "prices"
        test_chart._make_home(home, tmp_path / "new-idea.json", folder)
        port = _serve(self, str(home), str(folder))
        _, _, page = _get(port, f"/idea/{NAME}")
        links = re.findall(r'href="([^"]+\.svg)"', page)
        self.assertTrue(len(links) > 0, "the idea's page links no drawing")
        status, _, body = _get(port, links[0])
        self.assertEqual(status, 200, "the drawing's link did not answer 200")
        root = ET.fromstring(body)
        self.assertEqual(root.get("viewBox"), "0 0 640 480")
        self.assertEqual(
            len(_texts(root, "title")), 1, "the drawing does not have one title"
        )
        self.assertTrue("<script" not in body, "the drawing holds a script")
        self.assertEqual(
            body.count("http://"), 1, "the drawing does not hold one address"
        )
        legend = [t.text for t in _texts(root, "legend")]
        self.assertEqual(legend, ["price", "lower", "upper", "entry", "exit", "rsi"])
        for text in root.iter(SVG + "text"):
            first, last = _span(text)
            self.assertGreaterEqual(first, 0, f"{text.text} is cut off on the left")
            self.assertLessEqual(last, 640, f"{text.text} is cut off on the right")


def _small_drawing(prices_, strategy, settings, share="S01"):
    """The parsed small drawing of one share of a run with these settings, and its count of days."""
    result = run(strategy, prices_, settings).to_dict()
    text = figure.framed(prices_, strategy, settings, result, share, "final")
    return ET.fromstring(text), len(result["days"])


def _limit_values(test, root):
    """The value at each limit's height, read between the two level texts, and the upper text."""
    texts = [e for e in root.iter() if e.get("class") == "level"]
    test.assertEqual(len(texts), 2)
    top = [e for e in texts if e.get("y") == str(PANEL_TOP)]
    test.assertEqual(len(top), 1)
    high = float(top[0].text)
    low = float(next(e for e in texts if e is not top[0]).text)
    limits = [e for e in root.iter() if e.get("class") == "limit"]
    # 400 is the panel's height in its own units, the high at 0 and the low at 400
    values = [high - float(e.get("y1")) / 400 * (high - low) for e in limits]
    return values, top[0].text
