"""Day 07, C07.1 to C07.4: the page serves this computer only, answers GET, and prints its address.

Tracks B and C add ListPageTest and IdeaPageTest to this file later. The server is started
in-process on port 0; the command is run as a subprocess. Homes are temporary folders with
invented values only.
"""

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


def _home_with_an_idea(folder):
    card = {"name": "quiet-dip", "kind": "dip", "reason": "an invented reason"}
    idea = pathlib.Path(folder) / "ideas" / "quiet-dip"
    idea.mkdir(parents=True)
    (idea / "card.json").write_bytes(json.dumps(card).encode("utf-8"))
    record.add(folder, "quiet-dip", "proposed", "2026-01-05")
    record.add(
        folder, "quiet-dip", "try", "2026-01-06", try_number=1, above_holding="793.12"
    )
    return pathlib.Path(folder)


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
            # Track A reads no line of the record: a home with one names no idea, and has ideas
            self.assertTrue("quiet-dip" not in body, "the page names an idea")
            self.assertTrue(
                "no ideas yet" not in body, "a home with a record has no ideas"
            )

    def test_empty_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            port = self._port(self._run_serve(tmp))
            status, body = _ask(port, "GET", "/", f"127.0.0.1:{port}")
            self.assertEqual(status, 200)
            self.assertIn("no ideas yet", body)
