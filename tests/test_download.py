"""Day 03, Tracks B and C: the download fetches the bars from Alpaca and writes one file a share,
and its report. It covers C03.5 to C03.12 and C03.14. Each test asks a made-up Alpaca on 127.0.0.1.
"""

import http.server
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
KEY_ID = "KEYID-7f3a91"
SECRET = "SECRET-c4e2d8"
KEY_BYTES = json.dumps({"key_id": KEY_ID, "secret": SECRET}).encode()
FIRST_QUERY = {
    "symbols": ["KO,PEP,V"],
    "timeframe": ["1Day"],
    "start": ["2016-01-01T00:00:00Z"],
    "end": ["2026-06-30T23:59:59Z"],
    "adjustment": ["all"],
    "limit": ["10000"],
}
ASKED = "asked: {} shares, 2016-01-01 to 2026-06-30, corrected for splits, dividends and spin-offs (all), feed: {}"


def bar(day, close):
    return {"t": f"{day}T05:00:00Z", "c": close}


def page(bars, token=None):
    return 200, {"bars": bars, "next_page_token": token}


class FakeAlpaca:
    """Serves the answers in order, one per request; a request past the list gets a 500."""

    def __init__(self, answers):
        self.answers = list(answers)
        self.requests = []
        fake = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                parts = urllib.parse.urlsplit(self.path)
                names = ("APCA-API-KEY-ID", "APCA-API-SECRET-KEY")
                headers = {name: self.headers.get(name) for name in names}
                query = urllib.parse.parse_qs(parts.query)
                fake.requests.append((parts.path, query, headers))
                if fake.answers:
                    status, body = fake.answers.pop(0)
                else:
                    status, body = 500, {"message": "no answer left"}
                data = json.dumps(body).encode()
                self.send_response(status)
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, format, *args):
                pass

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        port = self.server.server_address[1]
        self.url = f"http://127.0.0.1:{port}/v2/stocks/bars"

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()


class DownloadTest(unittest.TestCase):
    maxDiff = None

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = pathlib.Path(folder.name)
        self.key = self.tmp / "key.json"
        self.key.write_bytes(KEY_BYTES)
        self.out = self.tmp / "prices"

    def run_download(self, key, out, url, *more, end="2026-06-30"):
        command = [sys.executable, "-m", "app", "download", "--end", end]
        command += ["--key", str(key), "--out", str(out), "--url", url, *more]
        env = dict(os.environ, no_proxy="127.0.0.1", NO_PROXY="127.0.0.1")
        done = subprocess.run(
            command, cwd=ROOT, capture_output=True, text=True, env=env, check=False
        )
        if "invalid choice: 'download'" in done.stderr:
            self.fail("app knows no download")
        return done

    def assert_request(self, request, want):
        path, query, headers = request
        self.assertEqual(path, "/v2/stocks/bars", "path")
        self.assertEqual(headers["APCA-API-KEY-ID"], KEY_ID, "key id header")
        self.assertEqual(headers["APCA-API-SECRET-KEY"], SECRET, "secret header")
        for key in sorted(set(query) | set(want)):
            self.assertEqual(query.get(key), want.get(key), key)
        self.assertEqual(query, want)

    def through_dot_dot(self, name):
        """A path to name in the repository that starts outside it and comes back in
        through ..: only a check that follows .. finds it inside. The test's folder is
        resolved first, since .. after a linked folder would end elsewhere."""
        base = self.tmp.resolve()
        return os.path.join(base, os.path.relpath(ROOT / name, base))

    def assert_file(self, name, want):
        self.assertEqual((self.out / name).read_bytes(), want, name)

    def assert_lines(self, got, want):
        """Line by line, so that a failure names the line and never shortens it."""
        for number, (line, wanted) in enumerate(zip(got, want), start=1):
            if line != wanted:
                self.fail(f"line {number} reads {line!r}, not {wanted!r}")
        self.assertEqual(len(got), len(want), "number of lines")

    def test_pages_and_query(self):
        import app.download  # noqa: F401

        fake = FakeAlpaca(
            [
                page(
                    {
                        "KO": [bar("2016-01-05", 42.5)],
                        "PEP": [bar("2016-01-04", 100.1)],
                    },
                    "TOKEN-ONE",
                ),
                page(
                    {
                        "KO": [bar("2016-01-04", 42.4), bar("2016-01-05", 42.5)],
                        "PEP": [bar("2016-01-05", 100.25)],
                    },
                    "TOKEN-TWO",
                ),
                page(
                    {
                        "V": [bar("2016-01-04", 75), bar("2016-01-05", 75.5)],
                        "XOM": [bar("2016-01-04", 90)],
                    }
                ),
            ]
        )
        with fake:
            done = self.run_download(
                self.key, self.out, fake.url, "--shares", "KO,PEP,V"
            )
        self.assertEqual(done.returncode, 0, "exit code")
        self.assert_lines(
            done.stdout.splitlines(),
            [
                ASKED.format(3, "Alpaca's choice"),
                "KO: 2 days, 2016-01-04 to 2016-01-05",
                "PEP: 2 days, 2016-01-04 to 2016-01-05",
                "V: 2 days, 2016-01-04 to 2016-01-05",
                "no gaps",
            ],
        )
        self.assertEqual(len(fake.requests), 3, "requests")
        wants = [
            FIRST_QUERY,
            dict(FIRST_QUERY, page_token=["TOKEN-ONE"]),
            dict(FIRST_QUERY, page_token=["TOKEN-TWO"]),
        ]
        for request, want in zip(fake.requests, wants):
            self.assert_request(request, want)
        names = sorted(p.name for p in self.out.iterdir())
        self.assertEqual(
            names, ["KO.csv", "PEP.csv", "V.csv", "download-report.txt"], "files"
        )
        self.assert_file("KO.csv", b"day,close\n2016-01-04,42.40\n2016-01-05,42.50\n")
        self.assert_file(
            "PEP.csv", b"day,close\n2016-01-04,100.10\n2016-01-05,100.25\n"
        )
        self.assert_file("V.csv", b"day,close\n2016-01-04,75.00\n2016-01-05,75.50\n")
        self.check_the_feed()

    def check_the_feed(self):
        """A second run, with --feed iex: the query asks for it and the report names it."""
        fake = FakeAlpaca([page({"KO": [bar("2016-01-04", 42.4)]})])
        with fake:
            done = self.run_download(
                self.key, self.tmp / "iex", fake.url, "--shares", "KO", "--feed", "iex"
            )
        self.assertEqual(len(fake.requests), 1, "requests of the second run")
        self.assert_request(
            fake.requests[0], dict(FIRST_QUERY, symbols=["KO"], feed=["iex"])
        )
        self.assertTrue(done.stdout.splitlines(), "stdout of the second run")
        self.assertEqual(done.stdout.splitlines()[0][-9:], "feed: iex", "feed")

    def test_cents(self):
        import app.download  # noqa: F401

        fake = FakeAlpaca(
            [
                page(
                    {
                        "KO": [
                            bar("2016-01-04", 42.404),
                            bar("2016-01-05", 42.415),
                            bar("2016-01-06", 42.425),
                        ]
                    }
                )
            ]
        )
        with fake:
            done = self.run_download(self.key, self.out, fake.url, "--shares", "KO")
        self.assertEqual(done.returncode, 0, "exit code")
        self.assert_lines(
            done.stdout.splitlines(),
            [
                ASKED.format(1, "Alpaca's choice"),
                "KO: 3 days, 2016-01-04 to 2016-01-06",
                "no gaps",
            ],
        )
        self.assertEqual(
            sorted(p.name for p in self.out.iterdir()),
            ["KO.csv", "download-report.txt"],
            "files",
        )
        self.assert_file(
            "KO.csv",
            b"day,close\n2016-01-04,42.40\n2016-01-05,42.42\n2016-01-06,42.43\n",
        )

    def test_the_key_is_never_printed(self):
        import app.download  # noqa: F401

        fake = FakeAlpaca([(403, {"message": "forbidden"})])
        with fake:
            done = self.run_download(self.key, self.out, fake.url, "--shares", "KO")
        self.assertEqual(done.returncode, 1, "exit code")
        self.assertEqual(done.stdout, "Alpaca answered 403\n", "stdout")
        text = done.stdout + done.stderr
        self.assertFalse(KEY_ID in text, "the key_id is printed")
        self.assertFalse(SECRET in text, "the secret is printed")

        fresh = self.tmp / "fresh"
        fake = FakeAlpaca(
            [page({"KO": [bar("2016-01-04", 42.4), bar("2016-01-05", 42.5)]})]
        )
        with fake:
            done = self.run_download(self.key, fresh, fake.url, "--shares", "KO")
        self.assertEqual(done.returncode, 0, "exit code")
        text = done.stdout + done.stderr
        self.assertFalse(KEY_ID in text, "the key_id is printed")
        self.assertFalse(SECRET in text, "the secret is printed")
        files = [p for p in fresh.rglob("*") if p.is_file()]
        self.assertTrue(files, "no file was read")
        for path in files:
            data = path.read_bytes()
            self.assertFalse(KEY_ID.encode() in data, "the key_id is in a file")
            self.assertFalse(SECRET.encode() in data, "the secret is in a file")

    def test_a_failed_download_changes_nothing(self):
        self.out.mkdir()
        (self.out / "KO.csv").write_bytes(b"day,close\n2015-12-31,40.00\n")
        (self.out / "PEP.csv").write_bytes(b"day,close\n2015-12-31,99.00\n")
        fake = FakeAlpaca(
            [
                page({"KO": [bar("2016-01-04", 41)]}, "TOKEN-ONE"),
                page({"PEP": [bar("2016-01-04", 101)]}, "TOKEN-TWO"),
                (500, {"message": "boom"}),
            ]
        )
        with fake:
            done = self.run_download(self.key, self.out, fake.url, "--shares", "KO,PEP")
        self.assertEqual(len(fake.requests), 3, "requests")
        self.assertEqual(fake.requests[1][1].get("page_token"), ["TOKEN-ONE"], "2nd")
        self.assertEqual(fake.requests[2][1].get("page_token"), ["TOKEN-TWO"], "3rd")
        self.assertEqual(done.stdout, "Alpaca answered 500\n", "stdout")
        self.assertEqual(done.returncode, 1, "exit code")
        names = sorted(p.name for p in self.out.iterdir())
        self.assertEqual(names, ["KO.csv", "PEP.csv"], "files")
        self.assert_file("KO.csv", b"day,close\n2015-12-31,40.00\n")
        self.assert_file("PEP.csv", b"day,close\n2015-12-31,99.00\n")

    def test_the_twenty_shares(self):
        from app.shares import TWENTY

        twenty = "KO,PEP,V,MA,HD,LOW,UPS,FDX,XOM,CVX,GM,F,JPM,BAC,VZ,T,UNP,CSX,LMT,NOC"
        self.assertEqual(",".join(TWENTY), twenty, "the twenty")
        self.assertIsInstance(TWENTY, tuple, "type")
        fake = FakeAlpaca([page({})])
        with fake:
            self.run_download(self.key, self.out, fake.url)
        self.assertEqual(list(self.out.glob("*.csv")), [], "a share with no rows")
        self.assertEqual(len(fake.requests), 1, "requests")
        symbols = [
            "KO,PEP,V,MA,HD,LOW,UPS,FDX,XOM,CVX,GM,F,JPM,BAC,VZ,T,UNP,CSX,LMT,NOC"
        ]
        self.assertEqual(fake.requests[0][1].get("symbols"), symbols, "symbols")

    def test_report_no_gaps(self):
        import app.download  # noqa: F401

        fake = FakeAlpaca(
            [
                page(
                    {
                        "KO": [bar("2016-01-04", 42.4), bar("2016-01-05", 42.5)],
                        "PEP": [bar("2016-01-04", 100), bar("2016-01-05", 101)],
                        "V": [bar("2016-01-04", 75), bar("2016-01-05", 75.5)],
                    }
                )
            ]
        )
        with fake:
            done = self.run_download(
                self.key, self.out, fake.url, "--shares", "KO,PEP,V"
            )
        self.assert_lines(
            done.stdout.splitlines(),
            [
                ASKED.format(3, "Alpaca's choice"),
                "KO: 2 days, 2016-01-04 to 2016-01-05",
                "PEP: 2 days, 2016-01-04 to 2016-01-05",
                "V: 2 days, 2016-01-04 to 2016-01-05",
                "no gaps",
            ],
        )
        self.assertEqual(done.returncode, 0, "exit code")
        report = (self.out / "download-report.txt").read_bytes()
        self.assertTrue(
            report == done.stdout.encode(),
            "the report file differs from what was printed",
        )

    def test_report_names_a_gap(self):
        import app.download  # noqa: F401

        fake = FakeAlpaca(
            [
                page(
                    {
                        "KO": [
                            bar("2016-01-04", 42.4),
                            bar("2016-01-05", 42.5),
                            bar("2016-01-06", 42.6),
                        ],
                        "PEP": [bar("2016-01-04", 100), bar("2016-01-06", 101)],
                    }
                )
            ]
        )
        with fake:
            done = self.run_download(self.key, self.out, fake.url, "--shares", "KO,PEP")
        self.assert_lines(
            done.stdout.splitlines(),
            [
                ASKED.format(2, "Alpaca's choice"),
                "KO: 3 days, 2016-01-04 to 2016-01-06",
                "PEP: 2 days, 2016-01-04 to 2016-01-06",
                "PEP: 2016-01-05 is missing",
            ],
        )
        self.assertEqual(done.returncode, 1, "exit code")

    def test_refuses_a_folder_in_the_repository(self):
        fake = FakeAlpaca([])
        with fake:
            done = self.run_download(
                self.key, "refused-prices", fake.url, "--shares", "KO"
            )
        self.assert_lines(
            done.stdout.splitlines(),
            ["refused-prices is inside the repository: real prices stay outside it"],
        )
        self.assertEqual(done.returncode, 1, "exit code")
        self.assertEqual(len(fake.requests), 0, "requests")
        self.assertFalse((ROOT / "refused-prices").exists(), "the folder was made")

        path = self.through_dot_dot("refused-prices")
        fake = FakeAlpaca([])
        with fake:
            done = self.run_download(self.key, path, fake.url, "--shares", "KO")
        self.assertEqual(len(fake.requests), 0, "requests of the .. path")
        self.assertEqual(done.returncode, 1, "exit code of the .. path")
        self.assertTrue(
            done.stdout
            == f"{path} is inside the repository: real prices stay outside it\n",
            "the .. path's line",
        )
        self.assertFalse((ROOT / "refused-prices").exists(), "the folder was made")

        import datetime

        from app.download import refusal

        refused = refusal(ROOT, self.key, datetime.date(2000, 1, 1))
        self.assertTrue(
            refused is not None, "the repository's own folder is not refused"
        )

    def test_refuses_a_key_in_the_repository(self):
        self.assertFalse(
            (ROOT / "missing-key.json").exists(), "a key file is in the repository"
        )
        fake = FakeAlpaca([])
        with fake:
            done = self.run_download(
                "missing-key.json", self.out, fake.url, "--shares", "KO"
            )
        if "FileNotFoundError" in done.stderr:
            self.fail("the key file was read: FileNotFoundError")
        self.assert_lines(
            done.stdout.splitlines(),
            ["missing-key.json is inside the repository: the key stays outside it"],
        )
        self.assertEqual(done.returncode, 1, "exit code")
        self.assertEqual(len(fake.requests), 0, "requests")
        self.assertFalse(self.out.exists(), "the folder was made")

        path = self.through_dot_dot("missing-key.json")
        fake = FakeAlpaca([])
        with fake:
            done = self.run_download(path, self.out, fake.url, "--shares", "KO")
        if "FileNotFoundError" in done.stderr:
            self.fail("the key file was read: FileNotFoundError")
        self.assertEqual(len(fake.requests), 0, "requests of the .. key")
        self.assertEqual(done.returncode, 1, "exit code of the .. key")
        self.assertTrue(
            done.stdout
            == f"{path} is inside the repository: the key stays outside it\n",
            "the .. key's line",
        )
        self.assertFalse(self.out.exists(), "the folder was made")

    def test_a_share_with_no_prices(self):
        import app.download  # noqa: F401

        fake = FakeAlpaca(
            [page({"KO": [bar("2016-01-04", 42.4), bar("2016-01-05", 42.5)]})]
        )
        with fake:
            done = self.run_download(self.key, self.out, fake.url, "--shares", "KO,GM")
        self.assert_lines(
            done.stdout.splitlines(),
            [
                ASKED.format(2, "Alpaca's choice"),
                "KO: 2 days, 2016-01-04 to 2016-01-05",
                "GM: no prices",
            ],
        )
        self.assertEqual(done.returncode, 1, "exit code")
        self.assertEqual(
            sorted(p.name for p in self.out.iterdir()),
            ["KO.csv", "download-report.txt"],
            "files",
        )

        fake = FakeAlpaca([page({})])
        with fake:
            done = self.run_download(
                self.key, self.tmp / "none", fake.url, "--shares", "GM"
            )
        self.assert_lines(
            done.stdout.splitlines(),
            [ASKED.format(1, "Alpaca's choice"), "GM: no prices"],
        )
        self.assertEqual(done.returncode, 1, "exit code when no share has a price")

    def test_another_source(self):
        import datetime
        from unittest import mock

        from app.download import download

        fake = FakeAlpaca(
            [
                page(
                    {
                        "KO": [bar("2016-01-04", 42.4), bar("2016-01-05", 42.415)],
                        "PEP": [bar("2016-01-04", 100.1), bar("2016-01-05", 100.25)],
                    }
                )
            ]
        )
        with fake:
            done = self.run_download(
                self.key, self.tmp / "alpaca", fake.url, "--shares", "KO,PEP"
            )
        self.assertEqual(done.returncode, 0, "exit code")

        rows = [
            ("KO", "2016-01-04", 42.4),
            ("KO", "2016-01-05", 42.415),
            ("PEP", "2016-01-04", 100.1),
            ("PEP", "2016-01-05", 100.25),
        ]
        calls = []

        def source(*args):
            calls.append(args)
            return rows

        end = datetime.date(2026, 6, 30)
        with mock.patch(
            "urllib.request.urlopen", side_effect=AssertionError("an address was asked")
        ):
            lines = download(self.tmp / "other", end, source, shares=("KO", "PEP"))
        want = [
            ASKED.format(2, "Alpaca's choice"),
            "KO: 2 days, 2016-01-04 to 2016-01-05",
            "PEP: 2 days, 2016-01-04 to 2016-01-05",
            "no gaps",
        ]
        self.assert_lines(lines, want)
        alpaca = (self.tmp / "alpaca" / "download-report.txt").read_text().splitlines()
        self.assert_lines(alpaca, want)
        self.assertTrue(
            calls == [(["KO", "PEP"], datetime.date(2016, 1, 1), end)],
            "the source's arguments",
        )
        self.assert_same_files("other", "alpaca")

    def assert_same_files(self, one, other):
        """The two folders under the test's folder hold the same files, byte for byte."""
        names = ["KO.csv", "PEP.csv", "download-report.txt"]
        for folder in (one, other):
            got = sorted(p.name for p in (self.tmp / folder).iterdir())
            self.assertEqual(got, names, folder)
        for name in names:
            same = (self.tmp / one / name).read_bytes() == (
                self.tmp / other / name
            ).read_bytes()
            self.assertTrue(same, name)

    def test_an_end_not_yet_passed(self):
        import datetime

        refused = "--end 2999-12-31 has not passed yet: download after it"
        fake = FakeAlpaca([])
        with fake:
            done = self.run_download(
                self.key, self.out, fake.url, "--shares", "KO", end="2999-12-31"
            )
        self.assert_lines(done.stdout.splitlines(), [refused])
        self.assertEqual(done.returncode, 1, "exit code")
        self.assertEqual(len(fake.requests), 0, "requests")
        self.assertFalse(self.out.exists(), "the folder was made")

        fake = FakeAlpaca([])
        with fake:
            done = self.run_download(
                self.tmp / "no-key.json",
                self.out,
                fake.url,
                "--shares",
                "KO",
                end="2999-12-31",
            )
        if "FileNotFoundError" in done.stderr:
            self.fail("the key file was read: FileNotFoundError")
        self.assert_lines(done.stdout.splitlines(), [refused])

        from app.download import refusal

        today = datetime.date(2026, 12, 30)
        self.assertEqual(
            refusal(self.tmp / "o", self.key, today, today=today),
            "--end 2026-12-30 has not passed yet: download after it",
            "the end of today",
        )
        self.assertIsNone(
            refusal(self.tmp / "o", self.key, datetime.date(2026, 12, 29), today=today),
            "the end has passed",
        )
        folder = refusal(
            ROOT / "refused-prices",
            ROOT / "missing-key.json",
            datetime.date(2999, 12, 31),
        )
        self.assertTrue(
            folder.endswith("is inside the repository: real prices stay outside it"),
            "the folder's refusal comes first",
        )
        key = refusal(
            self.tmp / "o", ROOT / "missing-key.json", datetime.date(2999, 12, 31)
        )
        self.assertTrue(
            key.endswith("the key stays outside it"),
            "the key's refusal comes before the end's",
        )
