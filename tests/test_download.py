"""Day 03, Track B: the download fetches the bars from Alpaca and writes one file a share.
It covers C03.5, C03.8, C03.9 and C03.12. Each test asks a made-up Alpaca on 127.0.0.1.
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

    def run_download(self, key, out, url, *more):
        command = [sys.executable, "-m", "app", "download", "--end", "2026-06-30"]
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

    def assert_file(self, name, want):
        self.assertEqual((self.out / name).read_bytes(), want, name)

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
        self.assertEqual(done.stdout, "downloaded: 3 shares\n", "stdout")
        self.assertEqual(len(fake.requests), 3, "requests")
        wants = [
            FIRST_QUERY,
            dict(FIRST_QUERY, page_token=["TOKEN-ONE"]),
            dict(FIRST_QUERY, page_token=["TOKEN-TWO"]),
        ]
        for request, want in zip(fake.requests, wants):
            self.assert_request(request, want)
        names = sorted(p.name for p in self.out.iterdir())
        self.assertEqual(names, ["KO.csv", "PEP.csv", "V.csv"], "files")
        self.assert_file("KO.csv", b"day,close\n2016-01-04,42.40\n2016-01-05,42.50\n")
        self.assert_file(
            "PEP.csv", b"day,close\n2016-01-04,100.10\n2016-01-05,100.25\n"
        )
        self.assert_file("V.csv", b"day,close\n2016-01-04,75.00\n2016-01-05,75.50\n")

        fake = FakeAlpaca([page({"KO": [bar("2016-01-04", 42.4)]})])
        with fake:
            self.run_download(
                self.key, self.tmp / "iex", fake.url, "--shares", "KO", "--feed", "iex"
            )
        self.assertEqual(len(fake.requests), 1, "requests of the second run")
        self.assert_request(
            fake.requests[0], dict(FIRST_QUERY, symbols=["KO"], feed=["iex"])
        )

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
        self.assertEqual(done.stdout, "downloaded: 1 shares\n", "stdout")
        self.assertEqual(
            sorted(p.name for p in self.out.iterdir()), ["KO.csv"], "files"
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
