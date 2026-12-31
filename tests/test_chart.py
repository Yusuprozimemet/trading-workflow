"""Day 08, C08.1-C08.5 and C08.14: the charts of the tests, drawn by app/chart.py and served by app/page.py.

The app is imported inside each test, so a missing module fails the test and not the run.
Every price is invented, and every home is a temporary folder outside the repository.
"""

import datetime
import http.client
import importlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import xml.etree.ElementTree as ET

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
SVG = "{http://www.w3.org/2000/svg}"
NAME = "dip-chart"
TODAY = datetime.date(2026, 12, 30)
# the same eight days and closes as tests/test_tester.py (copied, not imported)
EIGHT_DAYS = [datetime.date(2024, 1, day) for day in (2, 3, 4, 5, 8, 9, 10, 11)]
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


def _eight():
    import app.prices

    days = list(EIGHT_DAYS)
    closes = np.array(EIGHT_CLOSES, dtype=float)
    shares = ["AAA", "BBB"]
    falls = {"AAA": [], "BBB": []}
    return app.prices.Prices(None, "folder", days, shares, closes, falls)


def _polylines(text):
    # the points of every polyline, as (x, y) floats, grouped by class
    lines = {}
    for line in ET.fromstring(text).iter(SVG + "polyline"):
        pairs = line.get("points", "").split()
        points = [tuple(float(v) for v in pair.split(",")) for pair in pairs]
        lines.setdefault(line.get("class"), []).append(points)
    return lines


def _one_polyline(test, text, name):
    lines = _polylines(text)
    test.assertTrue(name in lines, f"the drawing has no {name} line")
    test.assertTrue(len(lines[name]) == 1, f"the drawing has more than one {name} line")
    return lines[name][0]


def _circles(text, name):
    return [
        c.attrib
        for c in ET.fromstring(text).iter(SVG + "circle")
        if c.get("class") == name
    ]


def _place(value, high, low):
    # the place of a value as the spec says it: 400 at the low, 0 at the high
    if high == low:
        return 200.0
    return 400 * (high - value) / (high - low)


def _get(port, path, host=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    conn.request("GET", path, headers={"Host": host or f"127.0.0.1:{port}"})
    response = conn.getresponse()
    body = response.read().decode("utf-8")
    kind = response.getheader("Content-Type", "").split(";")[0]
    conn.close()
    return response.status, kind, body


def _make_home(home, card_file, folder):
    # one BBRSI idea, run through the whole record, and the same invented prices saved in folder
    import app.ideas
    import app.prices
    import app.strategy

    home.mkdir(parents=True, exist_ok=True)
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
    card_file.write_bytes(json.dumps(card).encode("utf8"))
    prices = app.prices.invent(5000, "dip")
    app.ideas.propose(home, card_file, TODAY)
    app.ideas.approve(home, NAME, TODAY)
    app.ideas.try_older(home, NAME, prices, TODAY)
    app.ideas.lock(home, NAME, prices, TODAY)
    app.ideas.final(home, NAME, prices, TODAY)
    app.prices.save(prices, folder)


class ChartTest(unittest.TestCase):
    def test_marks_match_the_trades(self):
        import app.chart
        import app.ideas
        import app.prices
        import app.strategy
        import app.tester

        prices = app.prices.invent(5000, "dip")
        newer = app.ideas._cut(prices, prices.shares, app.ideas.LAST_NEWER)
        s = app.strategy.load(ROOT / "strategies" / "bbrsi.py")
        run = app.tester.run(s, newer, s.settings, first=app.ideas.FIRST_NEWER)
        result = run.to_dict()
        text = app.chart.svg(newer, s, s.settings, result, "S01")
        self.assertTrue(len(result["days"]) == 565, "the test does not have 565 days")
        indicators = s.indicators(newer.closes, s.settings)
        closes = newer.closes[-565:, 0]
        lower = indicators["lower"][-565:, 0]
        upper = indicators["upper"][-565:, 0]
        drawn = np.concatenate([closes, lower, upper])
        high, low = drawn.max(), drawn.min()
        expected = {
            "price": [(k, _place(v, high, low)) for k, v in enumerate(closes)],
            "lower": [(k, _place(v, high, low)) for k, v in enumerate(lower)],
        }
        for name, want in expected.items():
            got = _one_polyline(self, text, name)
            self.assertTrue(
                len(got) == 565, f"the {name} line does not have 565 points"
            )
            self.assertTrue(
                all(
                    abs(x - k) <= 0.01 and abs(y - v) <= 0.01
                    for (x, y), (k, v) in zip(got, want)
                ),
                f"the {name} line is not where the closes put it",
            )
        _one_polyline(self, text, "upper")
        trades = [t for t in result["trades"] if t["share"] == "S01"]
        self.assertTrue(len(trades) > 0, "S01 has no trade in the test")
        entries = _circles(text, "entry")
        exits = _circles(text, "exit")
        self.assertTrue(
            len(entries) == len(trades), "the entry marks are not the trades"
        )
        self.assertTrue(len(exits) == len(trades), "the exit marks are not the trades")
        got_in = sorted((c["data-day"], c["data-close"]) for c in entries)
        got_out = sorted((c["data-day"], c["data-close"]) for c in exits)
        want_in = sorted((t["bought"], t["bought_at"]) for t in trades)
        want_out = sorted((t["sold"], t["sold_at"]) for t in trades)
        self.assertTrue(
            got_in == want_in, "the entry marks do not carry the bought days"
        )
        self.assertTrue(
            got_out == want_out, "the exit marks do not carry the sold days"
        )

    def test_marks_stand_on_the_line(self):
        import app.chart
        import app.strategy
        import app.tester

        listed = app.strategy.load(ROOT / "tests" / "strategies" / "listed.py")
        eight = _eight()
        result = app.tester.run(listed, eight).to_dict()
        text = app.chart.svg(eight, listed, listed.settings, result, "AAA")
        entries = _circles(text, "entry")
        exits = _circles(text, "exit")
        self.assertTrue(
            sorted(c["cx"] for c in entries) == ["1.00", "5.00"],
            "entry x is not 1.00 and 5.00",
        )
        self.assertTrue(
            sorted(c["cx"] for c in exits) == ["3.00", "6.00"],
            "exit x is not 3.00 and 6.00",
        )
        price = dict(_one_polyline(self, text, "price"))
        for mark in entries + exits:
            x, y = float(mark["cx"]), float(mark["cy"])
            self.assertTrue(x in price, "a mark is not at a day of the price line")
            self.assertTrue(abs(y - price[x]) <= 1, "a mark is not on the price line")

    def test_lines_and_marks_can_be_told_apart(self):
        # without a fill and a stroke of its own, a browser fills each line as a solid black shape
        import app.chart
        import app.prices
        import app.strategy
        import app.tester

        prices = app.prices.invent(5000, "dip")
        s = app.strategy.load(ROOT / "strategies" / "bbrsi.py")
        result = app.tester.run(s, prices, s.settings).to_dict()
        text = app.chart.svg(prices, s, s.settings, result, "S01")
        lines = list(ET.fromstring(text).iter(SVG + "polyline"))
        self.assertTrue(len(lines) == 3, "the drawing does not have three lines")
        for line in lines:
            self.assertTrue(line.get("fill") == "none", "a line is filled as a shape")
            self.assertTrue(
                line.get("stroke") not in (None, "none"), "a line has no colour"
            )
            self.assertTrue(
                line.get("vector-effect") == "non-scaling-stroke",
                "a line's width is stretched with the drawing",
            )
        strokes = {line.get("class"): line.get("stroke") for line in lines}
        self.assertTrue(
            strokes["price"] not in (strokes["lower"], strokes["upper"]),
            "the price has the colour of a band",
        )
        entries = {c.get("fill") for c in _circles(text, "entry")}
        exits = {c.get("fill") for c in _circles(text, "exit")}
        self.assertTrue(
            len(entries) == 1 and None not in entries, "an entry has no colour"
        )
        self.assertTrue(len(exits) == 1 and None not in exits, "an exit has no colour")
        self.assertTrue(entries != exits, "an entry and an exit look the same")

    def test_bands_of_the_tests_settings(self):
        import app.chart
        import app.ideas
        import app.prices
        import app.strategy
        import app.tester

        older = app.ideas._cut(
            app.prices.invent(5000, "dip"), ["S01"], app.ideas.LAST_OLDER
        )
        s = app.strategy.load(ROOT / "strategies" / "bbrsi.py")
        wide = {**s.settings, "band_width": 2.5}
        result = app.tester.run(s, older, wide).to_dict()
        text = app.chart.svg(older, s, wide, result, "S01")
        lower = s.indicators(older.closes, wide)["lower"][:, 0]
        upper = s.indicators(older.closes, wide)["upper"][:, 0]
        drawn = np.concatenate(
            [older.closes[:, 0], lower[~np.isnan(lower)], upper[~np.isnan(upper)]]
        )
        high, low = drawn.max(), drawn.min()
        want = [
            (k, _place(v, high, low)) for k, v in enumerate(lower) if not np.isnan(v)
        ]
        got = _one_polyline(self, text, "lower")
        self.assertTrue(
            len(got) == len(want),
            "the lower line does not have a point for each day with a band",
        )
        self.assertTrue(
            all(
                abs(x - k) <= 0.01 and abs(y - v) <= 0.01
                for (x, y), (k, v) in zip(got, want)
            ),
            "the lower line is not where the 2.5 band puts it",
        )
        narrow = s.indicators(older.closes, {**s.settings, "band_width": 2.0})["lower"][
            :, 0
        ]
        other = [_place(v, high, low) for v in narrow if not np.isnan(v)]
        self.assertTrue(
            any(abs(y - v) > 0.01 for (_, y), v in zip(got, other)),
            "the lower line is the same as the 2.0 band's",
        )

    def test_no_chart_list(self):
        import app.chart
        import app.strategy
        import app.tester

        listed = app.strategy.load(ROOT / "tests" / "strategies" / "listed.py")
        eight = _eight()
        result = app.tester.run(listed, eight).to_dict()
        text = app.chart.svg(eight, listed, listed.settings, result, "AAA")
        lines = list(ET.fromstring(text).iter(SVG + "polyline"))
        self.assertTrue(
            len(lines) == 1, "a strategy without CHART draws more than the price"
        )
        self.assertTrue(
            lines[0].get("class") == "price", "the one line is not the price"
        )
        self.assertTrue(
            len(_circles(text, "entry")) == 2, "the entry marks are missing"
        )
        self.assertTrue(len(_circles(text, "exit")) == 2, "the exit marks are missing")


class ChartPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.tmp = pathlib.Path(tmp.name)
        cls.home = cls.tmp / "home"
        cls.folder = cls.tmp / "prices"
        _make_home(cls.home, cls.tmp / "new-idea.json", cls.folder)

    def _serve_page(self, prices):
        page = importlib.import_module("app.page")
        if prices is None:
            the_server = page.server(self.home, 0)
        else:
            the_server = page.server(self.home, 0, prices=prices)
        thread = threading.Thread(target=the_server.serve_forever, daemon=True)
        thread.start()

        def stop():
            the_server.shutdown()
            the_server.server_close()
            thread.join(10)

        self.addCleanup(stop)
        return the_server.server_address[1]

    def test_links_and_types(self):
        port = self._serve_page(str(self.folder))
        status, _, body = _get(port, f"/idea/{NAME}")
        self.assertTrue(status == 200, "the idea's page does not answer 200")
        links = sorted(re.findall(r'href="([^"]+\.svg)"', body))
        want = sorted(
            f"/idea/{NAME}/{test}/{share}.svg"
            for test in ("try-1", "final")
            for share in ("S01", "S02")
        )
        self.assertTrue(
            links == want, "the idea's page does not hold the four drawings"
        )
        for link in links:
            status, kind, _ = _get(port, link)
            self.assertTrue(
                status == 200 and kind == "image/svg+xml",
                "a drawing is not 200 image/svg+xml",
            )
        for path in (
            f"/idea/{NAME}/try-9/S01.svg",
            f"/idea/{NAME}/final/S03.svg",
            f"/idea/{NAME}/final/BAD.svg",
        ):
            self.assertTrue(
                _get(port, path)[0] == 404, "a drawing that does not exist is not 404"
            )
        copy = self.tmp / "copy-without-s02"
        shutil.copytree(self.folder, copy)
        (copy / "S02.csv").unlink()
        port = self._serve_page(str(copy))
        self.assertTrue(
            _get(port, f"/idea/{NAME}/final/S02.svg")[0] == 404,
            "a share with no prices is not 404",
        )

    def test_without_prices(self):
        port = self._serve_page(None)
        _, _, body = _get(port, f"/idea/{NAME}")
        self.assertTrue(
            "no prices given: no charts" in body,
            "the page does not say no prices given: no charts",
        )
        self.assertTrue(
            _get(port, f"/idea/{NAME}/final/S01.svg")[0] == 404,
            "a drawing without prices is not 404",
        )

    def test_a_drawing_stays_local(self):
        port = self._serve_page(str(self.folder))
        path = f"/idea/{NAME}/final/S01.svg"
        status, kind, body = _get(port, path)
        self.assertTrue(
            status == 200 and kind == "image/svg+xml",
            "the drawing is not 200 image/svg+xml",
        )
        self.assertTrue("<script" not in body, "the drawing holds a script")
        self.assertTrue(
            body.count("http://") + body.count("https://") == 1,
            "the drawing names more than one address",
        )
        self.assertTrue(
            'xmlns="http://www.w3.org/2000/svg"' in body,
            "the drawing does not name its namespace",
        )
        self.assertTrue(
            _get(port, path, host="example.com")[0] == 403,
            "a drawing reached by another name is not 403",
        )

    def test_a_try_shows_no_newer_day(self):
        proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "app",
                "serve",
                "--home",
                str(self.home),
                "--port",
                "0",
                "--prices",
                str(self.folder),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=ROOT,
        )

        def stop():
            proc.terminate()
            proc.wait(timeout=30)
            proc.stdout.close()
            proc.stderr.close()

        self.addCleanup(stop)
        got = []
        reader = threading.Thread(
            target=lambda: got.append(proc.stdout.readline()), daemon=True
        )
        reader.start()
        reader.join(30)
        if reader.is_alive():
            self.fail("serve printed no line within 30 seconds")
        line = got[0] if got else ""
        if not line.strip():
            proc.wait(timeout=30)
            errors = [part for part in proc.stderr.read().splitlines() if part.strip()]
            last = errors[-1] if errors else "nothing on stderr"
            last = last.replace(str(self.home), "<home>").replace(
                str(self.folder), "<prices>"
            )
            self.fail("serve printed nothing: " + last)
        port = int(re.search(r":(\d+)/", line).group(1))
        status, _, body = _get(port, f"/idea/{NAME}/try-1/S01.svg")
        self.assertTrue(status == 200, "the try's drawing is not 200")
        record = json.loads(
            (self.home / "ideas" / NAME / "try-1.json").read_text(encoding="utf8")
        )
        self.assertTrue("days" in record, "the try's record has no days")
        price = _one_polyline(self, body, "price")
        self.assertTrue(
            len(price) == len(record["days"]),
            "the price line does not stop at the try's days",
        )
        marks = _circles(body, "entry") + _circles(body, "exit")
        late = [mark["data-day"] for mark in marks if mark["data-day"] > "2024-10-31"]
        self.assertTrue(not late, "a mark of the try is after 2024-10-31")


if __name__ == "__main__":
    unittest.main()
