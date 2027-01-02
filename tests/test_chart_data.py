"""Day 14: the chart's data through the server, and what it does not serve (C14.6, C14.9, C14.10)."""

import http.client
import json
import pathlib
import shutil
import tempfile
import unittest

from tests import test_chart, test_figure

NAME = test_chart.NAME
ROOT = test_chart.ROOT


def _home(test):
    # one idea run through the whole record, its invented prices in a folder; cleaned up by the test
    tmp = tempfile.TemporaryDirectory()
    test.addCleanup(tmp.cleanup)
    tmp_path = pathlib.Path(tmp.name)
    home = tmp_path / "home"
    folder = tmp_path / "prices"
    test_chart._make_home(home, tmp_path / "new-idea.json", folder)
    return tmp_path, home, folder


def _closes(folder, share):
    # the closes of one share's CSV file, by day, as the file gives them
    lines = (folder / f"{share}.csv").read_text(encoding="utf8").splitlines()
    return dict(line.split(",") for line in lines[1:] if line)


def _both(test, port, case):
    # the data and the drawing of the final test's first share: both 500, with the same text
    data = test_chart._get(port, f"/chart/{NAME}/final/S01.json")
    drawing = test_chart._get(port, f"/idea/{NAME}/final/S01.svg")
    test.assertEqual(data[0], 500, f"{case}: the data answered {data[0]}")
    test.assertEqual(drawing[0], 500, f"{case}: the drawing answered {drawing[0]}")
    test.assertTrue(
        data[2] == drawing[2], f"{case}: the data's text differs from the drawing's"
    )
    test.assertTrue(bool(data[2]), f"{case}: the answer is empty")


def _without_the_last_day(test):
    # a new home whose folder lacks the final test's last day: the data says so, with a 500
    tmp, home, folder = _home(test)
    cut = tmp / "cut"
    shutil.copytree(folder, cut)
    for path in cut.glob("*.csv"):
        lines = path.read_bytes().split(b"\n")
        path.write_bytes(
            b"\n".join(line for line in lines if not line.startswith(b"2026-12-31,"))
        )
    port = test_figure._serve(test, str(home), str(cut))
    status, _, body = test_chart._get(port, f"/chart/{NAME}/final/S01.json")
    test.assertEqual(status, 500, f"the data answered {status} with a folder cut short")
    test.assertTrue(
        body == "S01: the folder has no price for 2026-12-31",
        "the data's text with a folder cut short is not the spec's",
    )


def _refused(test, port, addresses, want, note="", host=None):
    # each address answers want; the message names the request by its number, never its address
    for number, address in enumerate(addresses, 1):
        status, _, _ = test_chart._get(port, address, host)
        test.assertEqual(status, want, f"request {number} answered {status}{note}")


def _posted(test, port, addresses):
    # a POST with an empty body and this page's Host: each address answers 405
    for number, address in enumerate(addresses, 1):
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
        conn.request("POST", address, body=b"", headers={"Host": f"127.0.0.1:{port}"})
        status = conn.getresponse().status
        conn.close()
        test.assertEqual(status, 405, f"POST request {number} answered {status}")


class ChartDataTest(unittest.TestCase):
    def test_the_data_is_the_files(self):
        """C14.6: the data of each test and share answers 200 with the closes of its file."""
        import app.ideas

        _, home, folder = _home(self)
        port = test_figure._serve(self, str(home), str(folder))
        for test in ("try-1", "final"):
            for share in ("S01", "S02"):
                address = f"/chart/{NAME}/{test}/{share}.json"
                status, kind, body = test_chart._get(port, address)
                self.assertEqual(status, 200, f"{test} {share} answered {status}")
                self.assertEqual(
                    kind, "application/json", f"{test} {share} is not JSON"
                )
                data = json.loads(body)
                self.assertIn("lines", data, f"{test} {share} has no lines")
                self.assertTrue(data["lines"], f"{test} {share} has no lines")
                self.assertEqual(
                    data["lines"][0]["name"],
                    "price",
                    f"{test} {share}: first line is not price",
                )
                closes = _closes(folder, share)
                points = data["lines"][0]["points"]
                self.assertTrue(points, f"{test} {share}: the price line has no points")
                for point in points:
                    self.assertIn(
                        "value", point, f"{test} {share}: a price point has no value"
                    )
                    self.assertTrue(
                        point["time"] in closes,
                        f"{test} {share}: a price's day is not in the file",
                    )
                    self.assertTrue(
                        point["value"] == float(closes[point["time"]]),
                        f"{test} {share}: a price differs from the file's close",
                    )
                if test == "try-1":
                    self.assertTrue(
                        points[-1]["time"] <= app.ideas.LAST_OLDER.isoformat(),
                        f"{test} {share}: the try ends after the last older day",
                    )

    def test_a_file_that_cannot_be_read(self):
        """C14.9: a card, a record file or a strategy file that cannot be read answers 500 as the drawing does."""
        import app.record

        tmp, home, folder = _home(self)
        port = test_figure._serve(self, str(home), str(folder))
        card_file = home / "ideas" / NAME / "card.json"
        card = card_file.read_bytes()
        # the strategy is a copy in the scratch folder, so the repository's file stays as it is
        strategy = tmp / "strategy.py"
        shutil.copyfile(ROOT / "strategies" / "bbrsi.py", strategy)
        moved = json.loads(card)
        moved["strategy"] = str(strategy)
        card_file.write_bytes(json.dumps(moved).encode("utf8"))
        status, _, _ = test_chart._get(port, f"/idea/{NAME}/final/S01.svg")
        self.assertEqual(
            status, 200, f"the drawing with a copied strategy answered {status}"
        )
        strategy.write_bytes(b"not python (")
        _both(self, port, "the strategy file cannot be read")
        card_file.write_bytes(card)

        verdict = [
            event
            for event in app.record.read(home)
            if event["idea"] == NAME and event["event"] == "verdict"
        ][-1]
        (home / verdict["file"]).unlink()
        _both(self, port, "the record file is gone")

        card_file.write_bytes(b"not json")
        _both(self, port, "the card is not json")
        _without_the_last_day(self)


# what is not there: none of these addresses is served, with or without prices
_ABSENT = (
    "/script/page.py",
    "/script/../app/page.py",
    "/script/other.js",
    "/script/",
    "/script-draw.js",
    "/chart/unknown-idea/final/S01",
    "/chart/unknown-idea/final/S01.json",
    f"/chart/{NAME}/try-9/S01",
    f"/chart/{NAME}/try-9/S01.json",
    f"/chart/{NAME}/final/S09",
    f"/chart/{NAME}/final/S09.json",
)


class ChartAbsentTest(unittest.TestCase):
    def test_nothing_else_is_served(self):
        """C14.10 (a hold, green on main too): what is not there stays 404, with no script in the page.

        It must pass unedited after Track D's page, which adds the header and the list.
        """
        tmp, home, folder = _home(self)
        port = test_figure._serve(self, str(home), str(folder))
        _refused(self, port, _ABSENT, 404)

        cut = tmp / "cut"
        shutil.copytree(folder, cut)
        (cut / "S02.csv").unlink()
        cut_port = test_figure._serve(self, str(home), str(cut))
        _refused(
            self,
            cut_port,
            (f"/chart/{NAME}/final/S02", f"/chart/{NAME}/final/S02.json"),
            404,
            " with no file",
        )
        bare_port = test_figure._serve(self, str(home))
        _refused(
            self,
            bare_port,
            (f"/chart/{NAME}/final/S01", f"/chart/{NAME}/final/S01.json"),
            404,
            " without prices",
        )

        _posted(
            self,
            port,
            (
                "/script/draw.js",
                f"/chart/{NAME}/final/S01.json",
                f"/chart/{NAME}/final/S01",
            ),
        )
        _refused(
            self,
            port,
            ("/script/draw.js", f"/chart/{NAME}/final/S01.json"),
            403,
            " with another Host",
            host="example.com",
        )

        status, _, body = test_chart._get(port, f"/idea/{NAME}")
        self.assertEqual(status, 200, f"the idea's page answered {status}")
        self.assertTrue("<script" not in body, "the idea's page has a script tag")


if __name__ == "__main__":
    unittest.main()
