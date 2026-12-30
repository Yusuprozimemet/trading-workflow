"""Day 05, C05.1 to C05.4: an idea's card, its record and its approval.

Every test works in a temporary folder, with invented prices and invented cards, and
imports the app inside itself, so that a missing module fails the test and not the run.
"""

import datetime
import hashlib
import json
import os
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
TODAY = datetime.date(2026, 12, 30)
PASS_MARK = "good enough with 30 trades or more and a profit above holding after costs on the older prices"
SHARES = [f"S{number:02d}" for number in range(1, 21)]
CARD = {
    "name": "dip-one",
    "kind": "dip",
    "rule": "buy the listed days",
    "reason": "a test of the card",
    "strategy": "listed.py",
    "settings": {"buy": [[1, 1]], "sell": [[2, 1]]},
    "shares": SHARES,
}


class FolderTest(unittest.TestCase):
    def setUp(self):
        # the tests write with relative paths, so the working directory is a folder of their own
        old = os.getcwd()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        os.chdir(folder.name)
        self.addCleanup(os.chdir, old)
        listed = (ROOT / "tests" / "strategies" / "listed.py").read_bytes()
        pathlib.Path("listed.py").write_bytes(listed)
        pathlib.Path("uses_os.py").write_bytes(b"import os\n" + listed)

    def _ideas(self):
        self.assertTrue(
            (ROOT / "app" / "ideas.py").exists(), "there is no app/ideas.py"
        )
        import app.ideas

        return app.ideas

    def _record(self):
        self.assertTrue(
            (ROOT / "app" / "record.py").exists(), "there is no app/record.py"
        )
        import app.record

        return app.record

    def _write_card(self, path, **changes):
        card = dict(CARD)
        for key, value in changes.items():
            if value is None:
                card.pop(key, None)
            else:
                card[key] = value
        pathlib.Path(path).write_bytes(json.dumps(card).encode("utf8"))

    def _record_bytes(self, home="home"):
        path = pathlib.Path(home) / "record.jsonl"
        return path.read_bytes() if path.exists() else b""


class RecordTest(FolderTest):
    def test_chain(self):
        record = self._record()
        self._ideas()
        steps = [
            ("a", "proposed", {}),
            ("a", "approved", {}),
            ("b", "proposed", {"n": 3}),
            ("b", "approved", {}),
            ("c", "proposed", {}),
        ]
        added = [
            record.add("home", idea, event, TODAY, **fields)
            for idea, event, fields in steps
        ]
        read = record.read("home")
        numbers = [line["number"] for line in read]
        self.assertTrue(numbers == [1, 2, 3, 4, 5], "the lines are not numbered 1 to 5")
        self.assertTrue(added == read, "a line read back is not the line add returned")
        raw = pathlib.Path("home/record.jsonl").read_bytes()
        self.assertTrue(raw.endswith(b"\n"), "the record does not end with a newline")
        pieces = raw.split(b"\n")[:-1]
        self.assertEqual(len(pieces), 5)
        for number, piece in enumerate(pieces):
            line = json.loads(piece.decode("utf8"))
            with self.subTest(case=number + 1):
                self.assertIn("prev", line)
                if number == 0:
                    self.assertEqual(line["prev"], "")
                else:
                    expected = hashlib.sha256(pieces[number - 1]).hexdigest()
                    self.assertEqual(line["prev"], expected)
            self.assertTrue(
                piece == json.dumps(added[number], sort_keys=True).encode("utf8"),
                "a line is not its dict dumped",
            )
        self.assertEqual(record.read("no-record-here"), [])

    def test_a_changed_line_stops_everything(self):
        record = self._record()
        ideas = self._ideas()
        for name in ("a", "b"):
            self._write_card(f"{name}.json", name=name)
            ideas.propose("home", f"{name}.json", TODAY)
            ideas.approve("home", name, TODAY)
        self._write_card("c.json", name="c")
        ideas.propose("home", "c.json", TODAY)
        good = self._record_bytes()
        lines = good.split(b"\n")
        self.assertEqual(len(lines), 6)

        # line 3 with a different number: line 4 no longer follows it
        self.assertEqual(lines[2].count(b'"number": 3'), 1)
        changed = lines[2].replace(b'"number": 3', b'"number": 7')
        bad = b"\n".join(lines[:2] + [changed] + lines[3:])
        pathlib.Path("home/record.jsonl").write_bytes(bad)
        self._check_refused(
            ideas, record, bad, "record.jsonl: the chain breaks at line 4"
        )

        # line 3 taken out: line 3 (the old line 4) no longer follows line 2
        bad = b"\n".join(lines[:2] + lines[3:])
        pathlib.Path("home/record.jsonl").write_bytes(bad)
        self._check_refused(
            ideas, record, bad, "record.jsonl: the chain breaks at line 3"
        )

    def _check_refused(self, ideas, record, bad, line):
        self._write_card("d.json", name="d")
        with self.subTest(case="propose"):
            with self.assertRaises(ValueError) as ctx:
                ideas.propose("home", "d.json", TODAY)
            self.assertEqual(str(ctx.exception), line)
            self.assertTrue(self._record_bytes() == bad, "the record changed")
            self.assertFalse(
                pathlib.Path("home/ideas/d").exists(), "a refused card left a folder"
            )
        with self.subTest(case="approve"):
            with self.assertRaises(ValueError) as ctx:
                ideas.approve("home", "c", TODAY)
            self.assertEqual(str(ctx.exception), line)
            self.assertTrue(self._record_bytes() == bad, "the record changed")
        with self.subTest(case="read"):
            with self.assertRaises(ValueError) as ctx:
                record.read("home")
            self.assertEqual(str(ctx.exception), line)
        with self.subTest(case="add"):
            with self.assertRaises(ValueError) as ctx:
                record.add("home", "d", "proposed", TODAY)
            self.assertEqual(str(ctx.exception), line)
            self.assertTrue(self._record_bytes() == bad, "the record changed")


class CardTest(FolderTest):
    def test_propose_stores_the_card(self):
        ideas = self._ideas()
        self._write_card("card.json")
        line = ideas.propose("home", "card.json", TODAY)
        stored = pathlib.Path("home/ideas/dip-one/card.json").read_bytes()
        expected = dict(CARD, pass_mark=PASS_MARK)
        self.assertTrue(
            json.loads(stored.decode("utf8")) == expected,
            "the stored card is not the card with its pass mark",
        )
        self.assertTrue(
            stored
            == (json.dumps(expected, indent=2, sort_keys=True) + "\n").encode("utf8"),
            "the stored card is not the card dumped",
        )
        raw = pathlib.Path("home/record.jsonl").read_bytes()
        pieces = raw.split(b"\n")
        self.assertEqual(len(pieces), 2)
        self.assertTrue(
            json.loads(pieces[0].decode("utf8")) == line, "the record is not the line"
        )
        for key in ("number", "idea", "event", "day", "prev", "card_sha256"):
            self.assertIn(key, line)
        self.assertEqual(line["number"], 1)
        self.assertEqual(line["idea"], "dip-one")
        self.assertEqual(line["event"], "proposed")
        self.assertEqual(line["day"], "2026-12-30")
        self.assertEqual(line["prev"], "")
        self.assertEqual(line["card_sha256"], hashlib.sha256(stored).hexdigest())
        self.assertTrue(
            pieces[0] == json.dumps(line, sort_keys=True).encode("utf8"),
            "the line in the record is not the line dumped",
        )

    def test_propose_refuses(self):
        ideas = self._ideas()
        cases = [
            (1, {"reason": None}, "the card has no reason"),
            (2, {"kind": "pairs"}, 'kind "pairs" is not built yet'),
            (
                3,
                {"name": "Dip-one"},
                "the name Dip-one may hold small letters, digits and hyphens only",
            ),
            (
                4,
                {"settings": {"buy": [[1, 1]]}},
                "the card's settings are not the strategy's",
            ),
            (
                5,
                {"strategy": "uses_os.py"},
                "uses_os.py imports os: a strategy file may import numpy and math only",
            ),
            (
                8,
                {"name": 5},
                "the name 5 may hold small letters, digits and hyphens only",
            ),
        ]
        for number, changes, line in cases:
            with self.subTest(case=number):
                home = f"home{number}"
                self._write_card("card.json", **changes)
                before = self._record_bytes(home)
                with self.assertRaises(ValueError) as ctx:
                    ideas.propose(home, "card.json", TODAY)
                self.assertEqual(str(ctx.exception), line)
                self.assertTrue(
                    self._record_bytes(home) == before, "the record changed"
                )
                self.assertFalse(
                    pathlib.Path(home, "ideas").exists(), "a refused card left a folder"
                )
        with self.subTest(case=6):
            self._write_card("card.json")
            ideas.propose("home", "card.json", TODAY)
            before = self._record_bytes()
            with self.assertRaises(ValueError) as ctx:
                ideas.propose("home", "card.json", TODAY)
            self.assertEqual(str(ctx.exception), "dip-one is already in the record")
            self.assertTrue(self._record_bytes() == before, "the record changed")
            self.assertEqual(self._record_bytes().count(b"\n"), 1)
        with self.subTest(case=7):
            self._refuse_a_home_in_the_repository(ideas)

    def _refuse_a_home_in_the_repository(self, ideas):
        # the kind pairs too, so that without the home's check nothing is written in the repository
        home = str(ROOT / "no-such-home")
        self._write_card("card.json", kind="pairs")
        with self.assertRaises(ValueError) as ctx:
            ideas.propose(home, "card.json", TODAY)
        self.assertEqual(
            str(ctx.exception).replace(home, "<home>"),
            "<home> is inside the repository: the record of ideas stays outside it",
        )
        self.assertFalse(
            (ROOT / "no-such-home").exists(), "a home inside the repository was made"
        )


class ApprovalTest(FolderTest):
    def test_approve_once(self):
        ideas = self._ideas()
        self._write_card("card.json")
        ideas.propose("home", "card.json", TODAY)
        line = ideas.approve("home", "dip-one", TODAY)
        for key in ("event", "number", "idea"):
            self.assertIn(key, line)
        self.assertEqual(line["event"], "approved")
        self.assertEqual(line["number"], 2)
        self.assertEqual(line["idea"], "dip-one")
        before = self._record_bytes()
        with self.subTest(case=1):
            with self.assertRaises(ValueError) as ctx:
                ideas.approve("home", "dip-one", TODAY)
            self.assertEqual(str(ctx.exception), "dip-one is already approved")
            self.assertTrue(self._record_bytes() == before, "the record changed")
        with self.subTest(case=2):
            with self.assertRaises(ValueError) as ctx:
                ideas.approve("home", "dip-two", TODAY)
            self.assertEqual(str(ctx.exception), "dip-two is not in the record")
            self.assertTrue(self._record_bytes() == before, "the record changed")

    def test_a_changed_card(self):
        ideas = self._ideas()
        self._write_card("card.json")
        ideas.propose("home", "card.json", TODAY)
        path = pathlib.Path("home/ideas/dip-one/card.json")
        data = path.read_bytes()
        self.assertEqual(data.count(b"a test of the card"), 1)
        path.write_bytes(data.replace(b"a test of the card", b"a test of the cart"))
        with self.assertRaises(ValueError) as ctx:
            ideas.approve("home", "dip-one", TODAY)
        self.assertEqual(
            str(ctx.exception), "the card of dip-one was changed after it was proposed"
        )
        self.assertEqual(self._record_bytes().count(b"\n"), 1)
        path.unlink()
        with self.assertRaises(ValueError) as ctx:
            ideas.approve("home", "dip-one", TODAY)
        self.assertEqual(
            str(ctx.exception), "the card of dip-one was changed after it was proposed"
        )
        self.assertEqual(self._record_bytes().count(b"\n"), 1)


if __name__ == "__main__":
    unittest.main()
