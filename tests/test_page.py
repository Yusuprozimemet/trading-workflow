"""Day 07, C07.1 to C07.5 and C07.11: the page serves this computer only, answers GET, prints its
address, lists the ideas of the record, and answers 500 when the record is broken.

Track C adds the rest of IdeaPageTest to this file later. The server is started in-process on
port 0; the command is run as a subprocess. Homes are temporary folders with invented values only.
"""

import hashlib
import html.parser
import http.client
import importlib
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import threading
import unittest

from app import record

ROOT = pathlib.Path(__file__).resolve().parent.parent
REASON = "this page answers this computer only"
NAMES = ("calm-dip", "slow-dip", "late-dip", "odd-dip", "firm-dip", "good-dip")


def _home_with_an_idea(folder):
    card = {"name": "quiet-dip", "kind": "dip", "reason": "an invented reason"}
    idea = pathlib.Path(folder) / "ideas" / "quiet-dip"
    idea.mkdir(parents=True)
    (idea / "card.json").write_bytes(json.dumps(card).encode("utf-8"))
    record.add(folder, "quiet-dip", "proposed", "2026-01-05")
    record.add(
        folder,
        "quiet-dip",
        "try",
        "2026-01-06",
        try_number=1,
        above_holding="793.12",
        outcome="failed",
    )
    return pathlib.Path(folder)


# the events after the six proposals, in the record's order: line 7 onwards
_LATER = [
    ("slow-dip", "approved", "2026-01-06", {}),
    ("late-dip", "approved", "2026-01-06", {}),
    (
        "late-dip",
        "try",
        "2026-01-07",
        {
            "try_number": 1,
            "settings": {"days": 3},
            "trades": 12,
            "above_holding": "-41.50",
            "outcome": "failed",
            "file": "ideas/late-dip/try-1.json",
        },
    ),
    (
        "late-dip",
        "try",
        "2026-01-08",
        {
            "try_number": 2,
            "settings": {"days": 5},
            "trades": 9,
            "above_holding": "-12.25",
            "outcome": "failed",
            "file": "ideas/late-dip/try-2.json",
        },
    ),
    (
        "odd-dip",
        "refused",
        "2026-01-06",
        {"reason": "an invented reason to refuse"},
    ),
    ("firm-dip", "approved", "2026-01-06", {}),
    (
        "firm-dip",
        "try",
        "2026-01-07",
        {
            "try_number": 1,
            "settings": {"days": 4},
            "trades": 33,
            "above_holding": "250.75",
            "outcome": "good enough",
            "file": "ideas/firm-dip/try-1.json",
        },
    ),
    (
        "firm-dip",
        "locked",
        "2026-01-08",
        {"try_number": 1, "settings": {"days": 4}, "fingerprint": "ab" * 32},
    ),
    ("good-dip", "approved", "2026-01-06", {}),
    (
        "good-dip",
        "try",
        "2026-01-07",
        {
            "try_number": 1,
            "settings": {"days": 3},
            "trades": 35,
            "above_holding": "793.12",
            "outcome": "good enough",
            "file": "ideas/good-dip/try-1.json",
        },
    ),
    (
        "good-dip",
        "locked",
        "2026-01-08",
        {"try_number": 1, "settings": {"days": 3}, "fingerprint": "cd" * 32},
    ),
    ("good-dip", "opened", "2026-01-09", {"limit": 0.05, "opened_before": False}),
    (
        "good-dip",
        "verdict",
        "2026-01-09",
        {
            "verdict": "pass",
            "trades": 31,
            "above_holding": "512.4000",
            "above_holding_costs_doubled": "401.3300",
            "holding": "1200.5000",
            "luck": 0.0123,
            "limit": 0.05,
            "file": "ideas/good-dip/final.json",
        },
    ),
]


def _cards(folder):
    """Write the six cards; return the SHA-256 of each card's bytes, by name."""
    hashes = {}
    for name in NAMES:
        card = {
            "name": name,
            "kind": "dip",
            "rule": "buy after a fall of 3 days",
            "reason": f"an invented reason for {name}",
            "strategy": "strategies/dip.py",
            "settings": {"days": 3},
            "shares": ["AAA", "BBB"],
            "pass_mark": "an invented pass mark",
        }
        data = json.dumps(card, indent=2, sort_keys=True).encode("utf-8") + b"\n"
        path = folder / "ideas" / name / "card.json"
        path.parent.mkdir(parents=True)
        path.write_bytes(data)
        hashes[name] = hashlib.sha256(data).hexdigest()
    return hashes


def _six_ideas(folder):
    """Six cards and a sound record of their events, with invented values only."""
    folder = pathlib.Path(folder)
    hashes = _cards(folder)
    events = [
        (name, "proposed", "2026-01-05", {"card_sha256": hashes[name]})
        for name in NAMES
    ]
    events += _LATER
    for idea, event, day, fields in events:
        record.add(folder, idea, event, day, **fields)
    return folder, NAMES


class _RowParser(html.parser.HTMLParser):
    """Collects the rows of the list: one dict per <tr data-idea>, its cells by data-field."""

    def __init__(self):
        super().__init__()
        self.rows = []
        self.row = None
        self.field = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "tr" and "data-idea" in attrs:
            self.row = {"idea": attrs["data-idea"]}
            self.rows.append(self.row)
        if tag == "td" and self.row is not None and "data-field" in attrs:
            self.field = attrs["data-field"]
            self.row[self.field] = ""

    def handle_endtag(self, tag):
        if tag == "td":
            self.field = None
        if tag == "tr":
            self.row = None

    def handle_data(self, data):
        if self.field is not None:
            self.row[self.field] += data


def _rows(body):
    """The idea rows of the list page, in page order, each cell's text stripped."""
    parser = _RowParser()
    parser.feed(body)
    for row in parser.rows:
        for key in row:
            row[key] = row[key].strip()
    return parser.rows


def _start(test, home):
    page = importlib.import_module("app.page")
    s = page.server(home, 0)
    thread = threading.Thread(target=s.serve_forever, daemon=True)
    thread.start()

    def stop():
        s.shutdown()
        s.server_close()
        thread.join(10)

    test.addCleanup(stop)
    return s


def _ask(port, method, path, host):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    if host is None:
        connection.putrequest(method, path, skip_host=True)
        connection.endheaders()
    else:
        connection.request(method, path, headers={"Host": host})
    response = connection.getresponse()
    body = response.read().decode("utf-8")
    connection.close()
    return response.status, body


class LocalOnlyTest(unittest.TestCase):
    def test_bound_to_this_computer(self):
        with tempfile.TemporaryDirectory() as tmp:
            s = _start(self, pathlib.Path(tmp))
            self.assertEqual(s.server_address[0], "127.0.0.1")
            self.assertEqual(s.socket.getsockname()[0], "127.0.0.1")

    def test_no_host_option(self):
        help_run = subprocess.run(
            [sys.executable, "-m", "app", "serve", "--help"],
            capture_output=True,
            text=True,
            cwd=ROOT,
            timeout=60,
            check=False,
        )
        self.assertEqual(help_run.returncode, 0)
        self.assertTrue("--host" not in help_run.stdout, "serve --help names --host")
        with tempfile.TemporaryDirectory() as tmp:
            try:
                run = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "app",
                        "serve",
                        "--home",
                        tmp,
                        "--host",
                        "0.0.0.0",
                    ],
                    capture_output=True,
                    text=True,
                    cwd=ROOT,
                    timeout=60,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                self.fail("serve listened with --host")
        self.assertEqual(run.returncode, 2)
        self.assertIn("unrecognized arguments: --host 0.0.0.0", run.stderr)

    def test_other_host_names_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = _home_with_an_idea(tmp)
            s = _start(self, home)
            port = s.server_address[1]
            hosts = [
                ("192.168.1.20:8765", "192.168.1.20:8765"),
                ("example.com", "example.com"),
                ("localhost:<port>", f"localhost:{port}"),
                ("127.0.0.1", "127.0.0.1"),
                ("none", None),
            ]
            for path in ("/", "/idea/quiet-dip"):
                for label, host in hosts:
                    with self.subTest(path=path, host=label):
                        status, body = _ask(port, "GET", path, host)
                        self.assertEqual(status, 403)
                        self.assertTrue(REASON in body, "the refusal names no reason")
                        self.assertTrue(
                            "quiet-dip" not in body, "the body names an idea"
                        )
                        self.assertTrue(
                            "793.12" not in body, "the body holds a number of an idea"
                        )
            status, _ = _ask(port, "GET", "/", f"127.0.0.1:{port}")
            self.assertEqual(status, 200)

    def test_only_get(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = _home_with_an_idea(tmp)
            s = _start(self, home)
            port = s.server_address[1]
            before = (home / record.NAME).read_bytes()
            for method in ("POST", "PUT", "DELETE"):
                for path in ("/", "/idea/quiet-dip"):
                    with self.subTest(method=method, path=path):
                        status, _ = _ask(port, method, path, f"127.0.0.1:{port}")
                        self.assertEqual(status, 405)
            after = (home / record.NAME).read_bytes()
            self.assertTrue(before == after, "the record changed")

    def test_not_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = _home_with_an_idea(tmp)
            s = _start(self, home)
            port = s.server_address[1]
            for path in ("/nothing", "/idea/not-there"):
                with self.subTest(path=path):
                    status, _ = _ask(port, "GET", path, f"127.0.0.1:{port}")
                    self.assertEqual(status, 404)


class ServeCommandTest(unittest.TestCase):
    def _run_serve(self, home):
        proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "app",
                "serve",
                "--home",
                str(home),
                "--port",
                "0",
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
        line = got[0]
        if not line.strip():
            proc.wait(timeout=30)
            errors = [part for part in proc.stderr.read().splitlines() if part.strip()]
            last = errors[-1] if errors else "nothing on stderr"
            self.fail("serve printed nothing: " + last)
        return line.strip()

    def _port(self, line):
        match = re.fullmatch(r"the page is at http://127\.0\.0\.1:(\d+)/", line)
        self.assertTrue(match, "the line does not give http://127.0.0.1:<port>/")
        port = int(match.group(1))
        self.assertTrue(port != 0, "the port is 0")
        return port

    def test_prints_the_address(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = _home_with_an_idea(tmp)
            port = self._port(self._run_serve(home))
            status, body = _ask(port, "GET", "/", f"127.0.0.1:{port}")
            self.assertEqual(status, 200)
            self.assertTrue(
                "no ideas yet" not in body, "a home with a record has no ideas"
            )
            self.assertTrue("quiet-dip" in body, "the page names no idea")

    def test_empty_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            port = self._port(self._run_serve(tmp))
            status, body = _ask(port, "GET", "/", f"127.0.0.1:{port}")
            self.assertEqual(status, 200)
            self.assertIn("no ideas yet", body)


class ListPageTest(unittest.TestCase):
    def test_every_idea_and_the_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, _ = _six_ideas(tmp)
            s = _start(self, home)
            port = s.server_address[1]
            status, body = _ask(port, "GET", "/", f"127.0.0.1:{port}")
            rows = _rows(body)
            self.assertEqual([row["idea"] for row in rows], list(NAMES))
            self.assertEqual(status, 200)
            expected = [
                ("calm-dip", "proposed", "0", ""),
                ("slow-dip", "approved", "0", ""),
                ("late-dip", "failed", "2", ""),
                ("odd-dip", "refused: an invented reason to refuse", "0", ""),
                ("firm-dip", "locked", "1", ""),
                ("good-dip", "pass", "1", "pass"),
            ]
            for row, (name, state, tries, verdict) in zip(rows, expected):
                want = {
                    "idea": name,
                    "name": name,
                    "kind": "dip",
                    "state": state,
                    "tries": tries,
                    "verdict": verdict,
                }
                # field by field, so a wrong cell is reported short, not as two whole rows
                self.assertEqual(sorted(row), sorted(want))
                for field, value in want.items():
                    with self.subTest(idea=name, field=field):
                        self.assertEqual(row[field], value)
            count = "6 ideas: 1 pass, 0 fail, 0 not enough evidence, 1 refused, 4 not yet tested"
            # a fixed message, so a wrong count is reported without the whole page
            self.assertTrue(count in body, "the page does not count the six ideas")


class IdeaPageTest(unittest.TestCase):
    def test_a_changed_record_shows_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, names = _six_ideas(tmp)
            s = _start(self, home)
            port = s.server_address[1]
            path = pathlib.Path(home) / record.NAME
            original = path.read_bytes()
            lines = original.split(b"\n")
            self.assertEqual(
                lines[2].count(b'"number": 3'), 1, "line 3 has no number 3"
            )
            lines[2] = lines[2].replace(b'"number": 3', b'"number": 8')
            path.write_bytes(b"\n".join(lines))
            # no subTest: the first wrong answer ends the test, so its red is that answer
            for url in ("/", "/idea/good-dip"):
                status, body = _ask(port, "GET", url, f"127.0.0.1:{port}")
                self.assertEqual(status, 500)
                self.assertIn("record.jsonl: the chain breaks at line 4", body)
                for name in names:
                    self.assertTrue(name not in body, "the body names an idea")
            path.write_bytes(original)
            status, body = _ask(port, "GET", "/", f"127.0.0.1:{port}")
            self.assertEqual(status, 200)
            self.assertEqual([row["idea"] for row in _rows(body)], list(names))
