"""Day 14: the chart's page, its list of trades and the links to it (C14.7, C14.8, C14.13, C14.14)."""

import http.client
import json
import re
import shutil
import unittest

from tests import test_chart, test_chart_data, test_figure
from tests.test_panel import CLOSES, hand_days
from tests.test_points import LISTED_SHORT
from tests.test_tester import TesterHelpers

NAME = test_chart.NAME
CSP = (
    "default-src 'none'; script-src 'self'; connect-src 'self'; "
    "style-src 'unsafe-inline'; img-src 'self' data:"
)
ADDRESS = r"[a-z][a-z0-9+.-]*://[^\s\"'<>]+"
PAGE = f"/chart/{NAME}/final/S01"


def _headers(port, path):
    # the status and the headers of one answer, as the server sends them
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    conn.request("GET", path, headers={"Host": f"127.0.0.1:{port}"})
    response = conn.getresponse()
    response.read()
    conn.close()
    return response.status, dict(response.getheaders())


def _ok(test, port, path):
    # the answer to a path, which must be 200; its kind
    status, kind, _ = test_chart._get(port, path)
    test.assertEqual(status, 200, f"{path} did not answer 200")
    return kind


def _verdict(test, home):
    # the last verdict of the idea in the record: its file holds the final test
    import app.record

    events = app.record.read(home)
    verdicts = [e for e in events if e["idea"] == NAME and e["event"] == "verdict"]
    test.assertTrue(verdicts, "the idea has no verdict")
    return verdicts[-1]


def _final_trades(test, home):
    # the trades of S01 in the final test's record file, as the page reads them
    import app.files

    result = app.files.result(home, _verdict(test, home)["file"], "final", ("trades",))
    return [trade for trade in result["trades"] if trade["share"] == "S01"]


def _rows(body):
    # the cells of each row of the page's trades table that holds cells, as text
    table = re.search(r'<table data-part="trades">(.*?)</table>', body, re.DOTALL)
    rows = re.findall(r"<tr>(.*?)</tr>", table.group(1) if table else "", re.DOTALL)
    return [re.findall(r"<td>(.*?)</td>", row) for row in rows if "<td>" in row]


def _cut_folder(test):
    # a home whose folder lacks the final test's last day: the page and the data answer 500
    tmp, home, folder = test_chart_data._home(test)
    cut = tmp / "cut"
    shutil.copytree(folder, cut)
    for path in cut.glob("*.csv"):
        lines = path.read_bytes().split(b"\n")
        kept = [line for line in lines if not line.startswith(b"2026-12-31,")]
        path.write_bytes(b"\n".join(kept))
    return test_figure._serve(test, str(home), str(cut))


def _same_500(test, port, case):
    # the page and the data of the final test's first share: both 500, with the same text
    page = test_chart._get(port, PAGE)
    data = test_chart._get(port, PAGE + ".json")
    test.assertEqual(page[0], 500, f"{case}: the page answered {page[0]}")
    test.assertEqual(data[0], 500, f"{case}: the data answered {data[0]}")
    test.assertTrue(page[2] == data[2], f"{case}: the texts differ")
    test.assertTrue(bool(data[2]), f"{case}: the answer is empty")


class InteractiveChartTest(TesterHelpers, unittest.TestCase):
    def test_the_page_and_its_header(self):
        _, home, folder = test_chart_data._home(self)
        port = test_figure._serve(self, str(home), str(folder))
        status, headers = _headers(port, PAGE)
        self.assertEqual(status, 200, f"the page answered {status}")
        kind = headers.get("Content-Type", "").split(";")[0]
        self.assertEqual(kind, "text/html", "the page is not sent as html")
        policy = headers.get("Content-Security-Policy")
        self.assertTrue(policy == CSP, "the page's policy is not the spec's")
        n = len(_final_trades(self, home))
        self.assertTrue(n > 0, "the final test has no trade of S01")
        _, _, body = test_chart._get(port, PAGE)
        title = f"S01 · final · {n} trades"
        self.assertIn(f"<title>{title}</title>", body, "the title differs")
        self.assertIn(f"<h1>{title}</h1>", body, "the heading differs")
        scripts = re.findall(r"<script([^>]*)>(.*?)</script>", body, re.DOTALL)
        self.assertEqual(len(scripts), 2, "the page does not hold two scripts")
        self.assertEqual(body.count("<script"), 2, "the page holds a third script")
        self.assertEqual([text for _, text in scripts], ["", ""], "a script has a body")
        srcs = [re.findall(r'src="([^"]*)"', attrs) for attrs, _ in scripts]
        want = [["/script/lightweight-charts.js"], ["/script/draw.js"]]
        self.assertEqual(srcs, want, "the scripts differ")
        sources = re.findall(r'<div id="chart" data-source="([^"]*)"', body)
        self.assertEqual(sources, [PAGE + ".json"], "the chart's data differs")
        _ok(self, port, sources[0])
        self.assertIn(f'href="/idea/{NAME}/final/S01.svg"', body, "no picture link")
        _ok(self, port, f"/idea/{NAME}/final/S01.svg")

    def test_the_credit(self):
        _, home, folder = test_chart_data._home(self)
        port = test_figure._serve(self, str(home), str(folder))
        status, _, body = test_chart._get(port, PAGE)
        self.assertEqual(status, 200, f"the page answered {status}")
        notice = test_chart.ROOT / "vendor" / "lightweight-charts" / "NOTICE"
        words = notice.read_text(encoding="utf-8").split()
        addresses = [word for word in words if "://" in word]
        self.assertEqual(len(addresses), 1, "the notice holds not one address")
        address = addresses[0]
        found = re.findall(ADDRESS, body)
        self.assertTrue(
            found and all(f == address for f in found), "an address differs"
        )
        credit = re.search(r'<p data-part="credit">(.*?)</p>', body, re.DOTALL)
        self.assertTrue(credit is not None, "the page has no credit")
        link = f'<a href="{address}" rel="noreferrer">{address}</a>'
        self.assertIn(link, credit.group(1), "the credit does not link the address")
        self.assertIn("TradingView", credit.group(1), "the credit does not name it")
        anchors = re.findall(r'<a href="([^"]*)"([^>]*)>', body)
        external = [attrs for href, attrs in anchors if "://" in href]
        self.assertEqual(len(external), 1, "the page holds not one external link")
        self.assertIn('rel="noreferrer"', external[0], "the link has no noreferrer")
        values = re.findall(r'(?:src|href|data-source)="([^"]*)"', body)
        local = r"(/(?!/)|#trade-)"
        stray = [v for v in values if v != address and not re.match(local, v)]
        self.assertEqual(stray, [], "a link leaves the computer or is not local")

    def test_a_click_opens_the_chart(self):
        import app.ideas

        home, folder, prices, settings = test_figure._home(self)
        port = test_figure._serve(self, str(home), str(folder))
        app.ideas.try_older(home, NAME, prices, test_chart.TODAY)
        app.ideas.try_older(home, NAME, prices, test_chart.TODAY, settings=settings)
        _, _, body = test_chart._get(port, f"/idea/{NAME}")
        grid = re.search(r'<div data-part="chart-grid">(.*?)</div>', body, re.DOTALL)
        self.assertTrue(grid is not None, "the page holds no grid")
        pairs = re.findall(r'<a href="([^"]+)"><img src="([^"]+)"', grid.group(1))
        want = [
            (f"/chart/{NAME}/try-2/{s}", f"/idea/{NAME}/try-2/{s}.svg")
            for s in ("S01", "S02")
        ]
        self.assertTrue(pairs == want, "no image stands in a link to its chart")
        for href, _ in pairs:
            self.assertEqual(_ok(self, port, href), "text/html", "a chart is not html")
        details = re.search(
            r'<details data-part="all-charts">(.*?)</details>', body, re.DOTALL
        )
        self.assertTrue(details is not None, "the page has no list of charts")
        listed = details.group(1)
        for test in ("try-1", "try-2"):
            for share in ("S01", "S02"):
                chart = f'<a href="/chart/{NAME}/{test}/{share}">{test} {share}</a>'
                picture = f'<a href="/idea/{NAME}/{test}/{share}.svg">picture</a>'
                self.assertEqual(listed.count(chart), 1, f"no link to {test} {share}")
                self.assertEqual(
                    listed.count(picture), 1, f"no picture of {test} {share}"
                )
                _ok(self, port, f"/chart/{NAME}/{test}/{share}")
                _ok(self, port, f"/idea/{NAME}/{test}/{share}.svg")
        port = test_figure._serve(self, str(home))
        status, _, body = test_chart._get(port, f"/idea/{NAME}")
        self.assertEqual(status, 200, f"the page without prices answered {status}")
        self.assertNotIn("/chart/", body, "the page without prices links a chart")

    def test_a_page_that_cannot_be_made(self):
        tmp, home, folder = test_chart_data._home(self)
        port = test_figure._serve(self, str(home), str(folder))
        card_file = home / "ideas" / NAME / "card.json"
        card = card_file.read_bytes()
        # the strategy is a copy in the scratch folder, so the repository's file stays as it is
        strategy = tmp / "strategy.py"
        shutil.copyfile(test_chart.ROOT / "strategies" / "bbrsi.py", strategy)
        moved = json.loads(card)
        moved["strategy"] = str(strategy)
        card_file.write_bytes(json.dumps(moved).encode("utf8"))
        _ok(self, port, PAGE + ".json")
        strategy.write_bytes(b"not python (")
        _same_500(self, port, "the strategy file cannot be read")
        card_file.write_bytes(card)
        (home / _verdict(self, home)["file"]).unlink()
        _same_500(self, port, "the record file is gone")
        card_file.write_bytes(b"not json")
        _same_500(self, port, "the card is not json")
        _same_500(self, _cut_folder(self), "the folder lacks the final test's last day")

    def test_the_list_of_trades(self):
        import app.chart_page
        import app.points
        import app.strategy
        import app.tester

        _, home, folder = test_chart_data._home(self)
        port = test_figure._serve(self, str(home), str(folder))
        status, _, body = test_chart._get(port, PAGE)
        self.assertEqual(status, 200, f"the page answered {status}")
        trades = sorted(_final_trades(self, home), key=lambda t: t["bought"])
        sides = [trade.get("side") for trade in trades]
        self.assertNotIn("short", sides, "a trade is a short sale")
        rows = _rows(body)
        self.assertEqual(len(rows), len(trades), "the rows differ from the trades")
        status, _, text = test_chart._get(port, PAGE + ".json")
        self.assertEqual(status, 200, f"the data answered {status}")
        data = json.loads(text)
        self.assertIn("marks", data, "the data has no marks")
        # each trade's two marks by its number: the marks are in the order of their days
        entries = sorted(
            (m for m in data["marks"] if m["kind"] == "entry"), key=lambda m: m["trade"]
        )
        exits = sorted(
            (m for m in data["marks"] if m["kind"] == "exit"), key=lambda m: m["trade"]
        )
        got = [len(entries), len(exits)]
        self.assertEqual(got, [len(trades)] * 2, "the marks differ from the trades")
        for number, (row, trade) in enumerate(zip(rows, trades), 1):
            link = f'<a href="#trade-{number}">{number}</a>'
            want = [link, "long", trade["bought"], str(trade["bought_at"])]
            want += [trade["sold"], str(trade["sold_at"])]
            for cell, (got, wanted) in enumerate(zip(row, want), 1):
                self.assertEqual(got, wanted, f"row {number}, cell {cell}")
            entry, exit_ = entries[number - 1], exits[number - 1]
            marks = [entry["time"], entry["close"], exit_["time"], exit_["close"]]
            self.assertEqual(marks, row[2:], f"row {number} differs from its marks")
        self.assertNotIn('id="trade-', body, "a trade has an id on the page")
        strategy = app.strategy.load(LISTED_SHORT)
        prices = self.prices(hand_days(), CLOSES, ("AAA", "BBB"))
        record = app.tester.run(strategy, prices).to_dict()
        points = app.points.points(prices, strategy, strategy.settings, record, "AAA")
        short = _rows(app.chart_page.page(NAME, "final", "AAA", points))
        self.assertEqual(len(short), 1, "the short sale is not one row")
        self.assertEqual(
            short[0][1:3], ["short", "2024-01-03"], "the short sale differs"
        )
