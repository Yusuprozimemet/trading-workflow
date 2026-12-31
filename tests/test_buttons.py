"""Day 08, C08.7 and C08.11: stopping an idea, by ideas.stop and by the command, and the list of a stopped idea.
Every value is invented, and every home is a temporary folder outside the repository.
"""

import datetime
import importlib
import pathlib
import subprocess
import sys
import tempfile
import unittest

from tests import test_page

ROOT = pathlib.Path(__file__).resolve().parent.parent
STOP_DAY = datetime.date(2026, 1, 10)
COUNT = "6 ideas: 1 pass, 0 fail, 0 not enough evidence, 1 refused, 4 not yet tested"


def _record_bytes(home):
    return (pathlib.Path(home) / "record.jsonl").read_bytes()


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
