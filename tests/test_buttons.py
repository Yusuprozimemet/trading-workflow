"""Day 08, C08.6, C08.7, C08.8-C08.10, C08.11 and C08.15: the two buttons, stopping an idea by ideas.stop
and by the command, the list of a stopped idea, and the refusals of a press with no token, another site's
token or Origin, or an idea that cannot be pressed.
Every value is invented, and every home is a temporary folder outside the repository.
"""

import datetime
import http.client
import importlib
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
import urllib.parse

from tests import test_page

ROOT = pathlib.Path(__file__).resolve().parent.parent
STOP_DAY = datetime.date(2026, 1, 10)
REFUSED = "no token of this page, or another site's press"
COUNT = "6 ideas: 1 pass, 0 fail, 0 not enough evidence, 1 refused, 4 not yet tested"


def _record_bytes(home):
    return (pathlib.Path(home) / "record.jsonl").read_bytes()


def _press(port, name, action, token, origin=None, host=None):
    """A POST to one button; returns its status, its body and its Location header, if any."""
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    headers = {
        "Host": f"127.0.0.1:{port}" if host is None else host,
        "Content-Type": "application/x-www-form-urlencoded",
    }
    if origin is not None:
        headers["Origin"] = origin
    body = "" if token is None else urllib.parse.urlencode({"token": token})
    connection.request("POST", f"/idea/{name}/{action}", body=body, headers=headers)
    response = connection.getresponse()
    text = response.read().decode("utf-8")
    location = response.getheader("Location")
    connection.close()
    return response.status, text, location


def _not_pressed(port, method, path):
    """A request with no body; returns its status, its body and its Allow header, if any."""
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    connection.request(method, path, headers={"Host": f"127.0.0.1:{port}"})
    response = connection.getresponse()
    text = response.read().decode("utf-8")
    allow = response.getheader("Allow")
    connection.close()
    return response.status, text, allow


def _token(body):
    """The token of a page's buttons; none when the page has no button."""
    found = re.search(r'name="token" value="([^"]*)"', body)
    return found.group(1) if found else ""


class ButtonsTest(unittest.TestCase):
    def test_a_stopped_idea_does_nothing_more(self):
        ideas = importlib.import_module("app.ideas")
        with tempfile.TemporaryDirectory() as tmp:
            home, _ = test_page._six_ideas(pathlib.Path(tmp))
            for name in ("firm-dip", "good-dip"):
                line = ideas.stop(home, name, STOP_DAY)
                self.assertEqual(line["event"], "stopped")
                self.assertEqual(line["idea"], name)
                self.assertEqual(line["day"], "2026-01-10")
            before = _record_bytes(home)
            for name in ("firm-dip", "good-dip"):
                calls = (
                    (
                        "try",
                        lambda name=name: ideas.try_older(home, name, None, STOP_DAY),
                    ),
                    ("lock", lambda name=name: ideas.lock(home, name, None, STOP_DAY)),
                    (
                        "final",
                        lambda name=name: ideas.final(home, name, None, STOP_DAY),
                    ),
                    ("approve", lambda name=name: ideas.approve(home, name, STOP_DAY)),
                    ("stop", lambda name=name: ideas.stop(home, name, STOP_DAY)),
                )
                for step, call in calls:
                    with self.subTest(idea=name, step=step):
                        with self.assertRaises(ValueError) as caught:
                            call()
                        self.assertEqual(
                            str(caught.exception),
                            f"{name} was stopped on 2026-01-10",
                        )
            self.assertTrue(
                _record_bytes(home) == before, "a refused step changed the record"
            )

    def test_approve(self):
        record = importlib.import_module("app.record")
        with tempfile.TemporaryDirectory() as tmp:
            home, _ = test_page._six_ideas(pathlib.Path(tmp))
            s = test_page._start(self, home)
            port = s.server_address[1]
            host = f"127.0.0.1:{port}"
            _, first = test_page._ask(port, "GET", "/idea/calm-dip", host)
            before = len(record.read(home))
            status, _, location = _press(port, "calm-dip", "approve", _token(first))
            self.assertEqual(status, 303)
            self.assertTrue(
                location == "/idea/calm-dip", "approve did not answer with the page"
            )
            self.assertTrue(
                'data-button="approve"' in first, "the first page has no Approve form"
            )
            events = record.read(home)
            self.assertTrue(
                len(events) == before + 1, "approve did not add one line to the record"
            )
            self.assertEqual(events[-1]["event"], "approved")
            self.assertEqual(events[-1]["idea"], "calm-dip")
            _, page = test_page._ask(port, "GET", "/idea/calm-dip", host)
            self.assertTrue(
                "not yet approved" not in page, "the approved idea still says so"
            )
            self.assertTrue(
                'data-button="approve"' not in page, "the approved idea has an Approve"
            )
            self.assertTrue(
                'data-button="stop"' in page, "the approved idea has no Stop form"
            )

    def test_no_token_no_press(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, _ = test_page._six_ideas(pathlib.Path(tmp))
            first = test_page._start(self, home)
            first_port = first.server_address[1]
            _, page = test_page._ask(
                first_port, "GET", "/idea/calm-dip", f"127.0.0.1:{first_port}"
            )
            earlier = _token(page)
            second = test_page._start(self, home)
            port = second.server_address[1]
            before = _record_bytes(home)
            for action in ("approve", "stop"):
                for label, token in (
                    ("none", None),
                    ("wrong", "0" * 32),
                    ("earlier", earlier),
                ):
                    with self.subTest(action=action, token=label):
                        status, body, _ = _press(port, "calm-dip", action, token)
                        self.assertEqual(status, 403)
                        self.assertTrue(body == REFUSED, "the refusal's text differs")
            for method in ("GET", "PUT", "DELETE"):
                for action in ("approve", "stop"):
                    with self.subTest(method=method, action=action):
                        path = f"/idea/calm-dip/{action}"
                        status, body, allow = _not_pressed(port, method, path)
                        self.assertEqual(status, 405)
                        self.assertTrue(
                            allow == "POST" and body == "only POST is answered",
                            "a button's 405 does not name POST",
                        )
            self.assertTrue(
                _record_bytes(home) == before, "a press without its token changed it"
            )

    def test_another_site_cannot_press(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, _ = test_page._six_ideas(pathlib.Path(tmp))
            s = test_page._start(self, home)
            port = s.server_address[1]
            _, page = test_page._ask(port, "GET", "/idea/calm-dip", f"127.0.0.1:{port}")
            token = _token(page)
            before = _record_bytes(home)
            status, body, _ = _press(
                port, "calm-dip", "approve", token, origin="https://example.com"
            )
            self.assertEqual(status, 403)
            self.assertTrue(body == REFUSED, "the Origin refusal's text differs")
            self.assertTrue(
                _record_bytes(home) == before, "another site's Origin changed it"
            )
            status, body, _ = _press(
                port, "calm-dip", "approve", token, host="example.com"
            )
            self.assertEqual(status, 403)
            self.assertTrue(
                body == "this page answers this computer only",
                "the Host refusal's text differs",
            )
            self.assertTrue(_record_bytes(home) == before, "another Host changed it")
            status, _, _ = _press(
                port, "calm-dip", "approve", token, origin=f"http://127.0.0.1:{port}"
            )
            self.assertEqual(status, 303)
            status, _, _ = _press(port, "slow-dip", "stop", token)
            self.assertEqual(status, 303)

    def test_pressed_twice(self):
        record = importlib.import_module("app.record")
        with tempfile.TemporaryDirectory() as tmp:
            home, _ = test_page._six_ideas(pathlib.Path(tmp))
            s = test_page._start(self, home)
            port = s.server_address[1]
            _, page = test_page._ask(port, "GET", "/idea/calm-dip", f"127.0.0.1:{port}")
            token = _token(page)
            status, _, _ = _press(port, "calm-dip", "approve", token)
            self.assertEqual(status, 303)
            status, body, _ = _press(port, "calm-dip", "approve", token)
            self.assertEqual(status, 409)
            self.assertTrue(
                body == "calm-dip is already approved", "the second approve differs"
            )
            approved = [
                event
                for event in record.read(home)
                if event["idea"] == "calm-dip" and event["event"] == "approved"
            ]
            self.assertTrue(len(approved) == 1, "calm-dip is not approved once")
            status, _, _ = _press(port, "firm-dip", "stop", token)
            self.assertEqual(status, 303)
            status, body, _ = _press(port, "firm-dip", "stop", token)
            self.assertEqual(status, 409)
            stopped = [
                event
                for event in record.read(home)
                if event["idea"] == "firm-dip" and event["event"] == "stopped"
            ]
            self.assertTrue(len(stopped) == 1, "firm-dip is not stopped once")
            self.assertTrue(
                body == f"firm-dip was stopped on {stopped[0]['day']}",
                "the second stop differs",
            )

    def test_no_such_idea(self):
        record = importlib.import_module("app.record")
        with tempfile.TemporaryDirectory() as tmp:
            home, _ = test_page._six_ideas(pathlib.Path(tmp))
            s = test_page._start(self, home)
            port = s.server_address[1]
            _, page = test_page._ask(port, "GET", "/idea/calm-dip", f"127.0.0.1:{port}")
            token = _token(page)
            status, _, _ = _press(port, "no-such-idea", "approve", token)
            self.assertEqual(status, 404)
            # the token comes before the idea and the record: without it, 403 first
            status, _, _ = _press(port, "no-such-idea", "approve", None)
            self.assertEqual(status, 403)
            path = pathlib.Path(home) / record.NAME
            lines = path.read_bytes().split(b"\n")
            self.assertTrue(
                len(lines) > 2 and lines[2].count(b'"number": 3') == 1,
                "line 3 has no number 3",
            )
            lines[2] = lines[2].replace(b'"number": 3', b'"number": 8')
            path.write_bytes(b"\n".join(lines))
            status, _, _ = _press(port, "calm-dip", "stop", None)
            self.assertEqual(status, 403)
            status, _, _ = _press(port, "calm-dip", "stop", token)
            self.assertEqual(status, 500)

    def test_stop(self):
        ideas = importlib.import_module("app.ideas")
        record = importlib.import_module("app.record")
        with tempfile.TemporaryDirectory() as tmp:
            home, _ = test_page._six_ideas(pathlib.Path(tmp) / "a")
            other, _ = test_page._six_ideas(pathlib.Path(tmp) / "b")
            s = test_page._start(self, home)
            port = s.server_address[1]
            host = f"127.0.0.1:{port}"
            _, page = test_page._ask(port, "GET", "/idea/calm-dip", host)
            token = _token(page)
            days = {}
            for name in ("firm-dip", "good-dip"):
                status, _, location = _press(port, name, "stop", token)
                self.assertEqual(status, 303)
                self.assertTrue(
                    location == f"/idea/{name}", "stop did not answer with the page"
                )
                events = record.read(home)
                self.assertTrue(events, "the record is empty")
                line = events[-1]
                expected = ideas.stop(
                    other, name, datetime.date.fromisoformat(line["day"])
                )
                self.assertTrue(
                    line == expected, "the press did not record the command's line"
                )
                self.assertEqual(
                    sorted(line), ["day", "event", "idea", "number", "prev"]
                )
                days[name] = line["day"]
            for name in ("firm-dip", "good-dip"):
                _, page = test_page._ask(port, "GET", f"/idea/{name}", host)
                stopped = test_page._parts(page).get("", {}).get("stopped")
                self.assertTrue(
                    stopped == f"stopped on {days[name]}",
                    "the stopped idea's page has no stopped line",
                )
                self.assertTrue("<form" not in page, "a stopped idea's page has a form")
            _, body = test_page._ask(port, "GET", "/", host)
            rows = {row["idea"]: row for row in test_page._rows(body)}
            self.assertTrue(
                "firm-dip" in rows and "good-dip" in rows,
                "the list has no row for a stopped idea",
            )
            self.assertEqual(rows["firm-dip"]["state"], "locked, stopped")
            self.assertEqual(rows["good-dip"]["state"], "pass, stopped")
            self.assertEqual(rows["good-dip"]["verdict"], "pass")
            status, _, _ = _press(port, "calm-dip", "stop", token)
            self.assertEqual(status, 303)
            _, page = test_page._ask(port, "GET", "/idea/calm-dip", host)
            self.assertTrue(
                "not yet approved" in page, "a stopped proposed idea lost its line"
            )
            self.assertTrue("<form" not in page, "a stopped idea's page has a form")


class StopCommandTest(unittest.TestCase):
    def test_stop_from_the_command(self):
        ideas = importlib.import_module("app.ideas")
        with tempfile.TemporaryDirectory() as tmp:
            home, _ = test_page._six_ideas(pathlib.Path(tmp) / "a")
            other, _ = test_page._six_ideas(pathlib.Path(tmp) / "b")
            s = test_page._start(self, home)
            port = s.server_address[1]
            host = f"127.0.0.1:{port}"
            status, body = test_page._ask(port, "GET", "/", host)
            self.assertTrue(
                'data-part="stopped"' not in body,
                "the list has a stopped line with no stopped idea",
            )
            done = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "app",
                    "idea",
                    "stop",
                    "firm-dip",
                    "--home",
                    str(home),
                    "--today",
                    "2026-01-10",
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
            self.assertEqual(done.returncode, 0, done.stderr[-300:])
            record_module = importlib.import_module("app.record")
            from_command = record_module.read(home)[-1]
            from_function = ideas.stop(other, "firm-dip", STOP_DAY)
            self.assertEqual(from_command, from_function)
            self.assertEqual(
                sorted(from_command), ["day", "event", "idea", "number", "prev"]
            )
            self.assertEqual(from_command["event"], "stopped")
            self.assertIn("firm-dip: locked, stopped, tries: 1", ideas.ideas(home))
            status, body = test_page._ask(port, "GET", "/", host)
            self.assertEqual(status, 200)
            rows = {row["idea"]: row for row in test_page._rows(body)}
            self.assertTrue("firm-dip" in rows, "firm-dip is not in the list")
            self.assertEqual(rows["firm-dip"]["state"], "locked, stopped")
            self.assertTrue(
                f"<p>{COUNT}</p>\n" in body, "the count line is not Day 7's"
            )
            self.assertTrue(
                f'<p>{COUNT}</p>\n<p data-part="stopped">1 stopped</p>\n' in body,
                "no 1 stopped line under the count",
            )
