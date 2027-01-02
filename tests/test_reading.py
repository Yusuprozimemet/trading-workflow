"""S-readable-page.1 to S-readable-page.5: a drawing cuts off none of its texts, the drawings stand
side by side, an idea's page opens with its verdict and keeps the record's own texts in titled
tables that stay closed, and its words say what a number or a button means. Invented values only.
"""

import itertools
import pathlib
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET

from app import buttons, figure, page, prices, strategy, style, tester
from tests import test_page

ROOT = pathlib.Path(__file__).resolve().parent.parent
SVG = "{http://www.w3.org/2000/svg}"
# no common sans-serif font has a digit, a dash or a small letter wider than this on average
WIDEST = 0.62


def _drawing():
    # ten times the invented prices, so the closes run past 1,000
    invented = prices.invent(5000, "dip")
    invented = invented._replace(closes=invented.closes * 10)
    bbrsi = strategy.load(ROOT / "strategies" / "bbrsi.py")
    result = tester.run(bbrsi, invented, bbrsi.settings).to_dict()
    return ET.fromstring(
        figure.framed(invented, bbrsi, bbrsi.settings, result, "S01", "final")
    )


def _span(text):
    """The first and last x a text of the frame can reach."""
    wide = len(text.text) * WIDEST * float(text.get("font-size"))
    x = float(text.get("x"))
    before = {"middle": wide / 2, "end": wide}.get(text.get("text-anchor"), 0)
    return x - before, x - before + wide


def _idea(test, name):
    with tempfile.TemporaryDirectory() as tmp:
        home, _ = test_page._six_ideas(tmp)
        port = test_page._start(test, home).server_address[1]
        address = f"/idea/{name}" if name else "/"
        status, body = test_page._ask(port, "GET", address, f"127.0.0.1:{port}")
    test.assertEqual(status, 200)
    return body.split("</style>")[1]


class DrawingTest(unittest.TestCase):
    def test_no_text_is_cut_off(self):
        root = _drawing()
        width = float(root.get("viewBox").split()[2])
        texts = [text for text in root.iter(SVG + "text")]
        self.assertGreater(len(texts), 8, "the drawing has too few texts to check")
        for text in texts:
            first, last = _span(text)
            self.assertGreaterEqual(first, 0, f"{text.text} is cut off on the left")
            self.assertLessEqual(last, width, f"{text.text} is cut off on the right")
        for cls in ("day", "legend"):
            # only the texts of one row are compared: the panel's texts sit in a row of their own
            rows = {}
            for text in texts:
                if text.get("class") == cls:
                    rows.setdefault(text.get("y"), []).append(_span(text))
            for spans in rows.values():
                for before, after in itertools.pairwise(spans):
                    self.assertLess(before[1], after[0], f"two {cls} texts overlap")

    def test_the_two_bands_differ(self):
        # the bands are the plot's lines: the panel's RSI is a line of the frame, not of the plot
        plot = _drawing().find(f"{SVG}svg[@class='plot']")
        self.assertIsNotNone(plot, "the drawing has no plot")
        lines = {
            line.get("class"): line.get("stroke")
            for line in plot.iter(SVG + "polyline")
        }
        self.assertEqual(len(lines), 3)
        self.assertEqual(len(set(lines.values())), 3, f"two lines look alike: {lines}")


class PageTest(unittest.TestCase):
    def test_drawings_stand_side_by_side(self):
        rule = re.search(r"\ndiv\[data-part\^=chart\] \{([^}]*)\}", style.BLOCK)
        self.assertIsNotNone(rule, "the style has no rule for the drawings")
        self.assertIn("display: grid", rule[1])
        least = float(re.search(r"minmax\(min\(100%, (\d+)rem\), 1fr\)", rule[1])[1])
        gap = float(re.search(r"gap: (\d+)rem", rule[1])[1])
        whole = float(re.search(r"width: min\((\d+)rem", style.BLOCK)[1])
        self.assertGreaterEqual(whole, 2 * least + gap, "a row holds one drawing")

    def test_the_verdict_comes_first(self):
        body = _idea(self, "good-dip")
        details = body.find('<details data-part="record-details">')
        self.assertGreater(details, 0, "the record's tables are not in a closed part")
        self.assertLess(body.index('data-part="state"'), body.index("buy after a fall"))
        self.assertLess(body.index("buy after a fall"), details)
        shown, closed = body[:details], body[details:]
        self.assertFalse("<table" in shown, "a table of the record stands open")
        self.assertEqual(closed.count("<table"), closed.count("<caption>"))
        self.assertEqual(closed.count("<table"), 4)
        self.assertTrue("<tr><th>Try</th><th>Day</th>" in closed, "tries have no names")
        heads = re.findall(r"<th>([^<]*)</th>", closed)
        self.assertEqual([head for head in heads if "_" in head], [])

    def test_words_say_what_they_mean(self):
        # the page holds a random token, so a failure names what is missing and never prints the page
        said = "in the currency of the prices"
        self.assertTrue(said in _idea(self, "good-dip"), "the amounts have no unit")
        self.assertFalse(said in _idea(self, "calm-dip"), "a unit with no amounts")
        stop = [{"event": "proposed", "day": "2026-01-05"}]
        self.assertIn("Stop ends this idea for good", buttons.forms("a", stop, "t"))
        one = {"verdict": "", "refused": False}
        self.assertTrue(page._count([one]).startswith("1 idea: "), page._count([one]))
        self.assertTrue(page._count([one, one]).startswith("2 ideas: "))


if __name__ == "__main__":
    unittest.main()
