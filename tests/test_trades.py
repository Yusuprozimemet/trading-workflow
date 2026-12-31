"""Day 09, C09.5, C09.6 and C09.13: the trades of each test, and a card or a
record file that cannot be read."""

import html.parser
import http.client
import importlib
import json
import pathlib
import shutil
import tempfile
import threading
import unittest

from app import record
from tests import test_chart, test_page

FIELDS = ("share", "bought", "bought_at", "sold", "sold_at", "profit")


def _serve(test, home, prices=None):
    the_server = importlib.import_module("app.page").server(home, 0, prices=prices)
    thread = threading.Thread(target=the_server.serve_forever, daemon=True)
    thread.start()

    def stop():
        the_server.shutdown()
        the_server.server_close()
        thread.join(10)

    test.addCleanup(stop)
    return the_server.server_address[1]


def _ask(port, path):
    """The status and body of one GET, or (None, "") when the server closes with no answer."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    try:
        conn.request("GET", path, headers={"Host": f"127.0.0.1:{port}"})
        response = conn.getresponse()
        return response.status, response.read().decode("utf-8")
    except (http.client.HTTPException, ConnectionError):
        return None, ""
    finally:
        conn.close()


def _refused(test, answer, line, what):
    """A 500 that says line: the status first, so a page in its place is not quoted whole."""
    test.assertEqual(answer[0], 500, f"{what} answered another status")
    test.assertEqual(answer[1], line, what)


def _answered(test, answer, what):
    test.assertTrue(answer[0] is not None, f"the page gave no answer: {what}")
    return answer


class _TradesParser(html.parser.HTMLParser):
    """The trades parts of a page, in page order; self.all counts every <details> start tag."""

    def __init__(self):
        super().__init__()
        self.all = 0
        self.parts = []
        self._part = None
        self._row = None
        self._field = None
        self._in_summary = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "details":
            self.all += 1
            name = attrs.get("data-part") or ""
            if name.startswith("trades-"):
                self._part = {
                    "part": name,
                    "open": "open" in attrs,
                    "summary": "",
                    "rows": [],
                }
                self.parts.append(self._part)
        elif self._part is not None:
            if tag == "summary":
                self._in_summary = True
            elif tag == "tr":
                self._row = {}
            elif tag == "td" and "data-field" in attrs and self._row is not None:
                self._field = attrs["data-field"]
                self._row[self._field] = ""

    def handle_endtag(self, tag):
        if self._part is None:
            return
        if tag == "details":
            self._part = None
        elif tag == "summary":
            self._in_summary = False
            self._part["summary"] = self._part["summary"].strip()
        elif tag == "td":
            self._field = None
        elif tag == "tr":
            if self._row:
                self._part["rows"].append(self._row)
            self._row = None

    def handle_data(self, data):
        if self._part is None:
            return
        if self._in_summary:
            self._part["summary"] += data
        elif self._field is not None:
            self._row[self._field] += data


def _parts_of(body):
    parser = _TradesParser()
    parser.feed(body)
    parser.close()
    return parser


def _named(test, parts, name, what):
    names = [part["part"] for part in parts]
    test.assertIn(name, names, what)
    return parts[names.index(name)]


def _trades(count):
    """Invented trades, a different value in each; the first one is still open at the end."""
    return [
        {
            "share": "AAA" if n % 2 == 0 else "BBB",
            "decided": f"2023-12-2{n}",
            "bought": f"2024-01-0{n + 1}",
            "bought_at": f"2{n + 1}.10",
            "shares": f"{n + 1}00",
            "sold": f"2024-02-0{n + 1}",
            "sold_at": f"3{n + 1}.20",
            "profit": f"-1.2{n + 1}00",
            "at_end": n == 0,
        }
        for n in range(count)
    ]


def _three_tests(home):
    """An idea with two tries and a final test, and record files of 3, 0 and 2 trades."""
    folder = "ideas/three-tests"
    digest = test_page._one_card(home, "three-tests", "an invented reason")
    events = [
        ("proposed", "2026-01-05", {"card_sha256": digest}),
        ("approved", "2026-01-06", {}),
        (
            "try",
            "2026-01-07",
            {"try_number": 1, "settings": {"days": 3}, "trades": 3},
        ),
        (
            "try",
            "2026-01-08",
            {"try_number": 2, "settings": {"days": 5}, "trades": 0},
        ),
        (
            "locked",
            "2026-01-09",
            {"try_number": 2, "settings": {"days": 5}, "fingerprint": "ab" * 32},
        ),
        ("opened", "2026-01-10", {"limit": 0.05, "opened_before": False}),
        ("verdict", "2026-01-10", _VERDICT),
    ]
    for event, day, fields in events:
        if event == "try":
            number = fields["try_number"]
            fields = {**fields, "above_holding": "-41.50", "outcome": "failed"}
            fields["file"] = f"{folder}/try-{number}.json"
        record.add(home, "three-tests", event, day, **fields)
    files = {
        "try-1.json": _trades(3),
        "try-2.json": _trades(0),
        "final.json": _trades(2),
    }
    for name, trades in files.items():
        # try-2's file has no days: a trades part needs its trades only
        kept = (
            {"trades": trades}
            if name == "try-2.json"
            else {"days": [], "trades": trades}
        )
        data = json.dumps(kept).encode("utf8")
        (home / folder / name).write_bytes(data)
    return files


# the final test's line of the record, its numbers invented
_VERDICT = {
    "verdict": "pass",
    "trades": 2,
    "above_holding": "12.3400",
    "above_holding_costs_doubled": "10.0000",
    "holding": "100.0000",
    "luck": 0.0123,
    "limit": 0.05,
    "file": "ideas/three-tests/final.json",
}


class TradesTest(unittest.TestCase):
    def test_each_test_lists_its_trades(self):
        """C09.5: each test of an idea has a closed part with its trades, and a file that cannot be read says so."""
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        home = pathlib.Path(d.name)
        files = _three_tests(home)
        port = _serve(self, home)

        status, body = _answered(
            self, _ask(port, "/idea/three-tests"), "idea page three-tests"
        )
        self.assertTrue("<details" in body, "idea page three-tests holds no <details")
        self.assertEqual(status, 200, "idea page three-tests")
        parser = _parts_of(body)
        self.assertEqual(
            [part["part"] for part in parser.parts],
            ["trades-try-1", "trades-try-2", "trades-final"],
            "idea page three-tests: its trades parts",
        )
        for part in parser.parts:
            self.assertFalse(
                part["open"], f"idea page three-tests {part['part']} is open"
            )
        self.assertEqual(
            [part["summary"] for part in parser.parts],
            ["try-1: 3 trades", "try-2: 0 trades", "final: 2 trades"],
            "idea page three-tests: the summaries",
        )
        for test, trades in zip(("try-1", "try-2", "final"), files.values()):
            part = _named(
                self, parser.parts, f"trades-{test}", f"idea page three-tests {test}"
            )
            expected = [{field: trade[field] for field in FIELDS} for trade in trades]
            self.assertEqual(
                part["rows"], expected, f"idea page three-tests {test}: its rows"
            )

        self._no_file_no_part()
        self._a_file_that_cannot_be_read(home, port)

    def _no_file_no_part(self):
        """Day 7's idea with a verdict: its home holds no record file, so its page has no part."""
        d2 = tempfile.TemporaryDirectory()
        self.addCleanup(d2.cleanup)
        good = test_page._six_ideas(pathlib.Path(d2.name))[0]
        port2 = _serve(self, good)
        status, body = _answered(
            self, _ask(port2, "/idea/good-dip"), "idea page good-dip"
        )
        self.assertEqual(status, 200, "idea page good-dip")
        parts = _parts_of(body).parts
        self.assertEqual(parts, [], "idea page good-dip has a trades part")

    def _a_file_that_cannot_be_read(self, home, port):
        """The final test's file as not JSON, then as no record: the page still answers."""
        for content in (b"not json", b"{}"):
            with self.subTest(content=content):
                (home / "ideas" / "three-tests" / "final.json").write_bytes(content)
                status, body = _answered(
                    self, _ask(port, "/idea/three-tests"), "idea page three-tests"
                )
                self.assertEqual(status, 200, "idea page three-tests")
                parser = _parts_of(body)
                final = _named(
                    self, parser.parts, "trades-final", "idea page three-tests final"
                )
                self.assertEqual(
                    final["summary"],
                    "final: the record file cannot be read",
                    "idea page three-tests: the final part",
                )
                self.assertEqual(
                    final["rows"], [], "idea page three-tests: the final part's rows"
                )
                first = _named(
                    self, parser.parts, "trades-try-1", "idea page three-tests try-1"
                )
                self.assertEqual(first["summary"], "try-1: 3 trades")


BAD = ("gone-card", "text-card", "empty-card")


class UnreadableCardTest(unittest.TestCase):
    def _home(self, home):
        """Five ideas, each proposed, approved and tried; the three bad cards are spoiled after the record."""
        for name in ("gone-card", "text-card", "empty-card", "sound-dip"):
            digest = test_page._one_card(home, name, "an invented reason")
            record.add(home, name, "proposed", "2026-01-05", card_sha256=digest)
            record.add(home, name, "approved", "2026-01-06")
            record.add(
                home,
                name,
                "try",
                "2026-01-07",
                try_number=1,
                settings={"days": 3},
                trades=1,
                above_holding="1.00",
                outcome="failed",
                file=f"ideas/{name}/try-1.json",
            )
        folder = home / "ideas" / "no-shares"
        folder.mkdir(parents=True)
        card = {"name": "no-shares", "kind": "dip", "reason": "an invented reason"}
        (folder / "card.json").write_bytes(json.dumps(card).encode("utf8"))
        record.add(home, "no-shares", "proposed", "2026-01-05")
        record.add(home, "no-shares", "approved", "2026-01-06")
        record.add(
            home,
            "no-shares",
            "try",
            "2026-01-07",
            try_number=1,
            above_holding="793.12",
            outcome="failed",
        )
        (home / "ideas" / "gone-card" / "card.json").unlink()
        (home / "ideas" / "text-card" / "card.json").write_bytes(b"not json")
        (home / "ideas" / "empty-card" / "card.json").write_bytes(b"{}")

    def test_a_card_that_cannot_be_read(self):
        """C09.6: a card that cannot be read answers 500 for its idea and its drawings, and the list still shows the idea."""
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        tmp = pathlib.Path(d.name)
        home = tmp / "home"
        self._home(home)
        prices = tmp / "prices"
        prices.mkdir()

        port = _serve(self, home)
        for name in BAD:
            answer = _answered(self, _ask(port, f"/idea/{name}"), f"idea page {name}")
            _refused(
                self, answer, f"{name}: the card cannot be read", f"idea page {name}"
            )
        status, body = _answered(self, _ask(port, "/"), "the list page")
        self.assertEqual(status, 200, "the list page")
        rows = {row["idea"]: row for row in test_page._rows(body)}
        for name in BAD + ("sound-dip",):
            self.assertIn(name, rows, f"the list page has no row for {name}")
        for name in BAD:
            self.assertEqual(rows[name]["kind"], "", f"the list page kind of {name}")
        self.assertEqual(
            rows["sound-dip"]["kind"], "dip", "the list page kind of sound-dip"
        )
        for name in ("sound-dip", "no-shares"):
            status, _ = _answered(
                self, _ask(port, f"/idea/{name}"), f"idea page {name}"
            )
            self.assertEqual(status, 200, f"idea page {name}")

        port2 = _serve(self, home, prices=str(prices))
        for name in BAD:
            answer = _answered(
                self,
                _ask(port2, f"/idea/{name}/try-1/AAA.svg"),
                f"drawing {name} try-1 AAA",
            )
            _refused(
                self,
                answer,
                f"{name}: the card cannot be read",
                f"drawing {name} try-1 AAA",
            )
        answer = _answered(self, _ask(port2, "/idea/no-shares"), "idea page no-shares")
        _refused(
            self, answer, "no-shares: the card cannot be read", "idea page no-shares"
        )
        status, _ = _answered(
            self, _ask(port2, "/idea/sound-dip"), "idea page sound-dip"
        )
        self.assertEqual(status, 200, "idea page sound-dip")

    def test_a_drawing_that_cannot_be_made(self):
        """C09.13: a drawing whose folder lacks a day, or whose record file cannot be read, answers 500 with the reason."""
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        tmp = pathlib.Path(d.name)
        test_chart._make_home(tmp / "home", tmp / "new-idea.json", tmp / "prices")
        home = tmp / "home"
        name = test_chart.NAME
        verdict = [
            event
            for event in record.read(home)
            if event["idea"] == name and event["event"] == "verdict"
        ][-1]
        final = pathlib.Path(home, verdict["file"])
        days = json.loads(final.read_bytes().decode("utf8"))["days"]
        # two days taken out, one kept between them: the answer names the first
        day = days[len(days) // 2]["day"]
        later = days[len(days) // 2 + 2]["day"]

        cut = tmp / "cut"
        shutil.copytree(tmp / "prices", cut)
        for path in cut.rglob("*.csv"):
            lines = path.read_bytes().split(b"\n")
            kept = [
                line
                for line in lines
                if not line.startswith((day + ",").encode("utf8"))
                and not line.startswith((later + ",").encode("utf8"))
            ]
            path.write_bytes(b"\n".join(kept))

        port = _serve(self, home, prices=str(cut))
        answer = _answered(
            self, _ask(port, f"/idea/{name}/final/S01.svg"), f"drawing {name} final S01"
        )
        _refused(
            self,
            answer,
            f"S01: the folder has no price for {day}",
            f"drawing {name} final S01",
        )

        port2 = _serve(self, home, prices=str(tmp / "prices"))
        for content in (b"{}", b"[]", b"not json"):
            with self.subTest(content=content):
                final.write_bytes(content)
                answer = _answered(
                    self,
                    _ask(port2, f"/idea/{name}/final/S01.svg"),
                    f"drawing {name} final S01 of {content.decode()}",
                )
                _refused(
                    self,
                    answer,
                    "final: the record file cannot be read",
                    f"drawing {name} final S01 of {content.decode()}",
                )


if __name__ == "__main__":
    unittest.main()
