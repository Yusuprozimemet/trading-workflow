"""Day 09, C09.7-C09.9 and C09.11: the frame of a drawing, app/figure.py.

The app is imported inside each test, so a missing module fails the test and not the run.
Every price is invented, and every home is a temporary folder outside the repository.
"""

import importlib
import pathlib
import re
import tempfile
import threading
import unittest
import xml.etree.ElementTree as ET

import numpy as np

from tests import test_chart

ROOT = test_chart.ROOT
SVG = test_chart.SVG
NAME = test_chart.NAME
DAYS_TEXT = ["2024-01-02", "2024-01-03", "2024-01-05", "2024-01-09", "2024-01-11"]


def _plot(root):
    plots = [c for c in root if c.tag == SVG + "svg" and c.get("class") == "plot"]
    if len(plots) != 1:
        raise AssertionError("the frame does not hold exactly one plot")
    return plots[0]


def _texts(root, cls):
    return [t for t in root.iter(SVG + "text") if t.get("class") == cls]


def _first(elem, tag, cls):
    found = [c for c in elem.iter(SVG + tag) if c.get("class") == cls]
    if not found:
        raise AssertionError(f"the plot holds no {tag} of class {cls}")
    return found[0]


def _drawn(elem):
    # the lines and marks of a drawing, as each one's place and texts; None where absent
    names = ("class", "points", "cx", "cy", "data-day", "data-close")
    return [
        (c.tag, *(c.get(name) for name in names))
        for c in elem
        if c.tag in (SVG + "polyline", SVG + "circle")
    ]


class FigureTest(unittest.TestCase):
    def test_the_plot_is_the_drawing(self):
        import app.chart
        import app.figure
        import app.strategy
        import app.tester

        listed = app.strategy.load(ROOT / "tests" / "strategies" / "listed.py")
        eight = test_chart._eight()
        result = app.tester.run(listed, eight).to_dict()
        plain = app.chart.svg(eight, listed, listed.settings, result, "AAA")
        framed = app.figure.framed(
            eight, listed, listed.settings, result, "AAA", "try-1"
        )
        root = ET.fromstring(framed)
        plain_root = ET.fromstring(plain)
        self.assertEqual(
            root.get("viewBox"), "0 0 640 320", "the frame's viewBox differs"
        )
        self.assertTrue(
            "preserveAspectRatio" not in root.attrib, "the frame keeps an aspect ratio"
        )
        plot = _plot(root)
        self.assertEqual(plot.get("viewBox"), "0 0 7 400", "the plot's viewBox differs")
        self.assertEqual(plot.get("overflow"), "visible", "the plot's overflow differs")
        drawn = _drawn(plot)
        self.assertTrue(
            drawn == _drawn(plain_root),
            "the plot's lines and marks differ from the drawing",
        )
        self.assertEqual(len([d for d in drawn if d[0] == SVG + "polyline"]), 1)
        self.assertEqual(len([d for d in drawn if d[0] == SVG + "circle"]), 4)
        for circle in plot.iter(SVG + "circle"):
            self.assertTrue(
                circle.get("stroke") == circle.get("fill"),
                "a mark's stroke is not its fill",
            )
            self.assertEqual(
                circle.get("vector-effect"),
                "non-scaling-stroke",
                "a mark's stroke scales",
            )
            self.assertEqual(
                circle.get("stroke-width"), "6", "a mark's stroke is not 6 wide"
            )

    def test_title_days_and_closes(self):
        import app.chart
        import app.figure
        import app.strategy
        import app.tester

        listed = app.strategy.load(ROOT / "tests" / "strategies" / "listed.py")
        eight = test_chart._eight()
        result = app.tester.run(listed, eight).to_dict()
        root = ET.fromstring(
            app.figure.framed(eight, listed, listed.settings, result, "AAA", "try-1")
        )
        titles = _texts(root, "title")
        self.assertEqual(len(titles), 1, "the frame does not have one title")
        self.assertEqual(titles[0].text, "AAA · try-1 · 2 trades", "the title differs")
        days = _texts(root, "day")
        self.assertEqual([d.text for d in days], DAYS_TEXT, "the days differ")
        xs = [float(d.get("x")) for d in days]
        self.assertTrue(
            all(xs[i] < xs[i + 1] for i in range(len(xs) - 1)),
            "the days' x do not rise",
        )
        closes = _texts(root, "close")
        self.assertEqual(
            [c.text for c in closes], ["24.00", "22.00", "19.99"], "the closes differ"
        )
        ys = [float(c.get("y")) for c in closes]
        self.assertEqual(
            ys.index(min(ys)),
            [c.text for c in closes].index("24.00"),
            "24.00 is not on top",
        )

    def test_a_short_test(self):
        import app.figure
        import app.prices
        import app.strategy
        import app.tester

        listed = app.strategy.load(ROOT / "tests" / "strategies" / "listed.py")
        days = list(test_chart.EIGHT_DAYS)
        closes = np.array(test_chart.EIGHT_CLOSES, dtype=float)
        falls = {"AAA": [], "BBB": []}
        short = app.prices.Prices(
            None, "folder", days[:3], ["AAA", "BBB"], closes[:3], falls
        )
        result = app.tester.run(listed, short).to_dict()
        root = ET.fromstring(
            app.figure.framed(short, listed, listed.settings, result, "AAA", "try-1")
        )
        self.assertEqual(
            [d.text for d in _texts(root, "day")],
            ["2024-01-02", "2024-01-03", "2024-01-04"],
            "the three days differ",
        )
        self.assertEqual(
            _plot(root).get("viewBox"), "0 0 2 400", "the three-day viewBox differs"
        )
        one = app.prices.Prices(
            None, "folder", days[:1], ["AAA", "BBB"], closes[:1], falls
        )
        one_result = {"days": [{"day": "2024-01-02"}], "trades": []}
        root = ET.fromstring(
            app.figure.framed(one, listed, listed.settings, one_result, "AAA", "try-1")
        )
        self.assertEqual(
            [d.text for d in _texts(root, "day")], ["2024-01-02"], "the one day differs"
        )
        self.assertEqual(
            _plot(root).get("viewBox"), "0 0 1 400", "the one-day viewBox differs"
        )
        self.assertEqual(
            [t.text for t in _texts(root, "legend")],
            ["price"],
            "a share with no trade has a legend for marks it lacks",
        )

    def test_the_legend(self):
        import app.figure
        import app.prices
        import app.strategy
        import app.tester

        prices = app.prices.invent(5000, "dip")
        strategy = app.strategy.load(ROOT / "strategies" / "bbrsi.py")
        result = app.tester.run(strategy, prices, strategy.settings).to_dict()
        framed = app.figure.framed(
            prices, strategy, strategy.settings, result, "S01", "final"
        )
        root = ET.fromstring(framed)
        plot = _plot(root)
        self.assertEqual(
            [t.text for t in _texts(root, "legend")],
            ["price", "lower", "upper", "entry", "exit"],
            "the legend's kinds differ",
        )
        drawn = [
            _first(plot, "polyline", "price").get("stroke"),
            _first(plot, "polyline", "lower").get("stroke"),
            _first(plot, "polyline", "upper").get("stroke"),
            _first(plot, "circle", "entry").get("fill"),
            _first(plot, "circle", "exit").get("fill"),
        ]
        keys = [
            r.get("fill") for r in root.iter(SVG + "rect") if r.get("class") == "key"
        ]
        self.assertTrue(keys == drawn, "a legend swatch differs from its drawn colour")
        listed = app.strategy.load(ROOT / "tests" / "strategies" / "listed.py")
        eight = test_chart._eight()
        listed_result = app.tester.run(listed, eight).to_dict()
        listed_root = ET.fromstring(
            app.figure.framed(
                eight, listed, listed.settings, listed_result, "AAA", "try-1"
            )
        )
        self.assertEqual(
            [t.text for t in _texts(listed_root, "legend")],
            ["price", "entry", "exit"],
            "the listed drawing's legend differs",
        )

    def test_the_server_sends_the_frame(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        tmp_path = pathlib.Path(tmp.name)
        home = tmp_path / "home"
        folder = tmp_path / "prices"
        test_chart._make_home(home, tmp_path / "new-idea.json", folder)
        the_server = importlib.import_module("app.page").server(
            home, 0, prices=str(folder)
        )
        thread = threading.Thread(target=the_server.serve_forever, daemon=True)
        thread.start()

        def stop():
            the_server.shutdown()
            the_server.server_close()
            thread.join(10)

        self.addCleanup(stop)
        port = the_server.server_address[1]
        _, _, page = test_chart._get(port, f"/idea/{NAME}")
        links = re.findall(r'href="([^"]+\.svg)"', page)
        self.assertTrue(len(links) > 0, "the idea's page links no drawing")
        status, _, body = test_chart._get(port, links[0])
        self.assertEqual(status, 200, "the drawing's link did not answer 200")
        root = ET.fromstring(body)
        viewbox = root.get("viewBox")
        self.assertTrue(
            viewbox == "0 0 640 320", f"the drawing's root viewBox is {viewbox}"
        )
        self.assertEqual(
            len(_texts(root, "title")), 1, "the drawing does not have one title"
        )
        self.assertTrue("<script" not in body, "the drawing holds a script")
        self.assertEqual(
            body.count("http://"), 1, "the drawing does not hold one address"
        )
