"""Day 09, C09.7-C09.9, C09.11 and C09.12: the frame of a drawing, app/figure.py,
and the small charts on an idea's page.

The app is imported inside each test, so a missing module fails the test and not the run.
Every price is invented, and every home is a temporary folder outside the repository.
"""

import html.parser
import importlib
import json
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

        # BBRSI with no PANEL: its panel adds a key to the legend, which this test does not count;
        # tests/test_rsi_panel.py imports this module, so its import is inside the test
        from tests.test_rsi_panel import bbrsi_copy

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        prices = app.prices.invent(5000, "dip")
        strategy = app.strategy.load(bbrsi_copy(directory.name, panel=False))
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
            viewbox == "0 0 640 480", f"the drawing's root viewBox is {viewbox}"
        )
        self.assertEqual(
            len(_texts(root, "title")), 1, "the drawing does not have one title"
        )
        self.assertTrue("<script" not in body, "the drawing holds a script")
        self.assertEqual(
            body.count("http://"), 1, "the drawing does not hold one address"
        )


class _Parts(html.parser.HTMLParser):
    # the page's grids, its links and the drawings' links in the details, as the page holds them
    def __init__(self):
        super().__init__()
        self.stack = []  # the open div and details tags, each with its data-part
        self.grids = []  # one list of (src, alt) per grid
        self.values = []  # every src and href value on the page
        self.svg_links = []  # (href, inside the all-charts details) for each .svg href
        self.all_charts_tags = []  # the start tag attributes of each all-charts details
        self.grid_hrefs = []  # each href met inside a grid
        self.grid_in_details = []  # for each grid, whether it is inside the all-charts details

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for name in ("src", "href"):
            if attrs.get(name) is not None:
                self.values.append(attrs[name])
        part = attrs.get("data-part")
        if tag == "div" and part == "chart-grid":
            self.grids.append([])
            self.grid_in_details.append(self._inside("all-charts"))
        if attrs.get("href") is not None and self._inside("chart-grid"):
            self.grid_hrefs.append(attrs["href"])
        if tag == "img" and self._inside("chart-grid"):
            self.grids[-1].append((attrs.get("src"), attrs.get("alt")))
        if tag == "details" and part == "all-charts":
            self.all_charts_tags.append(attrs)
        href = attrs.get("href") or ""
        if tag == "a" and href.endswith(".svg"):
            self.svg_links.append((href, self._inside("all-charts")))
        if tag in ("div", "details"):
            self.stack.append((tag, part))

    def handle_endtag(self, tag):
        if tag in ("div", "details") and self.stack:
            self.stack.pop()

    def _inside(self, part):
        return any(p == part for _, p in self.stack)


def _serve(test, home, folder=None):
    # the page's server on a free port, stopped by a cleanup of the test
    the_server = importlib.import_module("app.page").server(home, 0, prices=folder)
    thread = threading.Thread(target=the_server.serve_forever, daemon=True)
    thread.start()

    def stop():
        the_server.shutdown()
        the_server.server_close()
        thread.join(10)

    test.addCleanup(stop)
    return the_server.server_address[1]


def _home(test):
    # one idea, approved and not yet tried, and invented prices saved in a folder of the home
    import app.ideas
    import app.prices
    import app.strategy

    tmp = tempfile.TemporaryDirectory()
    test.addCleanup(tmp.cleanup)
    tmp_path = pathlib.Path(tmp.name)
    home = tmp_path / "home"
    folder = tmp_path / "prices"
    home.mkdir(parents=True)
    strategy = ROOT / "strategies" / "bbrsi.py"
    settings = app.strategy.load(strategy).settings
    card = {
        "name": NAME,
        "kind": "dip",
        "rule": "buy when the price falls below the lower band",
        "reason": "an invented reason",
        "strategy": str(strategy),
        "settings": settings,
        "shares": ["S01", "S02"],
    }
    card_file = tmp_path / "new-idea.json"
    card_file.write_bytes(json.dumps(card).encode("utf8"))
    prices = app.prices.invent(5000, "dip")
    app.ideas.propose(home, card_file, test_chart.TODAY)
    app.ideas.approve(home, NAME, test_chart.TODAY)
    app.prices.save(prices, folder)
    return home, folder, prices, settings


def _page(test, port):
    # the idea's page as the server sends it, and the parts of it
    _, _, body = test_chart._get(port, f"/idea/{NAME}")
    parts = _Parts()
    parts.feed(body)
    return body, parts


def _check_grid(test, parts, last, shares):
    # the page holds one grid, with one image of each share of the last test
    test.assertEqual(
        len(parts.grids), 1, f"the page holds {len(parts.grids)} grids, not one"
    )
    srcs = [src for src, _ in parts.grids[0]]
    alts = [alt for _, alt in parts.grids[0]]
    test.assertTrue(
        srcs == [f"/idea/{NAME}/{last}/{share}.svg" for share in shares],
        f"the grid's sources are not the {last} drawings",
    )
    test.assertTrue(
        alts == [f"{last} {share}" for share in shares],
        f"the grid's alt texts are not the {last} drawings",
    )
    test.assertTrue(
        parts.grid_hrefs == [f"/chart/{NAME}/{last}/{share}" for share in shares],
        f"no image stands in a link to its {last} chart",
    )
    test.assertEqual(
        parts.grid_in_details, [False], "the grid is inside the all-charts details"
    )
    return srcs


def _check_links(test, port, parts, srcs):
    # every image answers as an SVG, and no link leaves this computer
    for src in srcs:
        status, kind, _ = test_chart._get(port, src)
        test.assertEqual(status, 200, f"{src} did not answer 200")
        test.assertEqual(kind, "image/svg+xml", f"{src} is not sent as an SVG")
    for value in parts.values:
        local = value.startswith("/") and not value.startswith("//")
        test.assertTrue(
            local or value.startswith(("http://127.0.0.1:", "http://127.0.0.1/")),
            f"a link leaves the computer: {value}",
        )


class GridTest(unittest.TestCase):
    def test_the_last_test_is_shown(self):
        import app.ideas

        home, folder, prices, settings = _home(self)
        port = _serve(self, home, str(folder))
        status, _, body = test_chart._get(port, f"/idea/{NAME}")
        self.assertEqual(status, 200, "the page of an idea not yet tried is not 200")
        self.assertTrue(
            "chart-grid" not in body, "the page of an idea not yet tried holds a grid"
        )
        app.ideas.try_older(home, NAME, prices, test_chart.TODAY)
        app.ideas.try_older(home, NAME, prices, test_chart.TODAY, settings=settings)
        body, parts = _page(self, port)
        self.assertTrue("<img" in body, "the page holds no <img")
        srcs = _check_grid(self, parts, "try-2", ["S01", "S02"])
        _check_links(self, port, parts, srcs)
        hrefs = sorted(href for href, _ in parts.svg_links)
        self.assertEqual(
            hrefs,
            sorted(
                f"/idea/{NAME}/{test}/{share}.svg"
                for test in ("try-1", "try-2")
                for share in ("S01", "S02")
            ),
            "the drawings' links differ from the four of the two tries",
        )
        self.assertTrue(
            all(inside for _, inside in parts.svg_links),
            "a drawing's link is not inside the all-charts details",
        )
        self.assertEqual(
            len(parts.all_charts_tags),
            1,
            "the page does not hold one all-charts details",
        )
        self.assertTrue(
            "open" not in parts.all_charts_tags[0],
            "the all-charts details starts open",
        )
        app.ideas.lock(home, NAME, prices, test_chart.TODAY)
        app.ideas.final(home, NAME, prices, test_chart.TODAY)
        port = _serve(self, home, str(folder))
        _, parts = _page(self, port)
        _check_grid(self, parts, "final", ["S01", "S02"])
        port = _serve(self, home)
        body, _ = _page(self, port)
        self.assertTrue(
            "chart-grid" not in body, "the page without prices holds a grid"
        )
        self.assertTrue("<img" not in body, "the page without prices holds an <img")
