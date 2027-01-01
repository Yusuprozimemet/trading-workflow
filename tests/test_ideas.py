"""Day 05, C05.1 to C05.4, C05.6 to C05.11 and C05.20: an idea's card, its record and its approval.

Every test works in a temporary folder, with invented prices and invented cards, and
imports the app inside itself, so that a missing module fails the test and not the run.
"""

import datetime
import hashlib
import json
import os
import pathlib
import re
import tempfile
import unittest
from unittest import mock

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
BBRSI = {
    "band_days": 20,
    "band_width": 2.0,
    "rsi_days": 14,
    "rsi_buy": 30,
    "rsi_sell": 70,
}
LISTED = {"buy": [[1, 1], [5, 1], [4, 2]], "sell": [[3, 1], [6, 1]]}
# a strategy that buys on every day it is handed beyond 2,304 days, and never sells
GREEDY = """import numpy as np

SETTINGS = {}


def indicators(close, settings):
    return {}


def buy(close, ind, settings):
    return np.full(np.asarray(close).shape, np.asarray(close).shape[0] > 2304, dtype=bool)


def sell(close, ind, settings):
    return np.full(np.asarray(close).shape, False, dtype=bool)
"""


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
        bbrsi = (ROOT / "strategies" / "bbrsi.py").read_bytes()
        pathlib.Path("bbrsi.py").write_bytes(bbrsi)
        tomorrow = (ROOT / "planted" / "tomorrow.py").read_bytes()
        pathlib.Path("tomorrow.py").write_bytes(tomorrow)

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
            (2, {"kind": "trend"}, 'kind "trend" is not built yet'),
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
        # the kind trend, not built, so that without the home's check nothing is written in the repository
        home = str(ROOT / "no-such-home")
        self._write_card("card.json", kind="trend")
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


class WorkTest(FolderTest):
    def _approved(self, name, **card_changes):
        ideas = self._ideas()
        self._write_card(f"{name}.json", name=name, **card_changes)
        ideas.propose("home", f"{name}.json", TODAY)
        ideas.approve("home", name, TODAY)

    def _dip(self):
        from app.prices import invent

        return invent(5000, "dip")

    def _lines(self):
        return self._record().read("home")

    def _last(self):
        lines = self._lines()
        self.assertTrue(len(lines) > 0, "the record is empty")
        return lines[-1]

    def _field(self, line, key):
        self.assertTrue(key in line, f"the line has no {key}")
        return line[key]


class TryTest(WorkTest):
    def test_only_older_prices(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "try_older"), "there is no try_older")
        pathlib.Path("greedy.py").write_bytes(GREEDY.encode("utf8"))
        self._approved("greedy", strategy="greedy.py", settings={})
        with mock.patch("app.ideas.uses_the_future", return_value=None) as check:
            line = ideas.try_older("home", "greedy", self._dip(), TODAY)
        self.assertTrue(check.call_count == 1, "the check was not called once")
        handed = check.call_args.args[1]
        self.assertTrue(
            handed.closes.shape[0] == 2304, "the check was not handed 2304 days"
        )
        self.assertTrue(
            handed.days[-1] == datetime.date(2024, 10, 31),
            "the check was not handed days up to 2024-10-31",
        )
        self.assertTrue(self._field(line, "trades") == 0, "the try made a trade")
        self.assertTrue(self._field(line, "outcome") == "failed", "the try passed")
        path = pathlib.Path("home", "ideas", "greedy", "try-1.json")
        self.assertTrue(path.exists(), "there is no try-1.json")
        data = json.loads(path.read_text(encoding="utf8"))
        self.assertTrue(self._field(data, "trades") == [], "the file holds a trade")
        days = self._field(data, "days")
        self.assertTrue(len(days) > 0, "the file holds no days")
        self.assertTrue(
            self._field(days[-1], "day") == "2024-10-31", "the file ends on another day"
        )
        self.assertTrue(
            all(self._field(day, "day") <= "2024-10-31" for day in days),
            "the file holds a day after 2024-10-31",
        )

    def test_good_enough_and_failed(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "try_older"), "there is no try_older")
        self._approved("bbrsi", strategy="bbrsi.py", settings=BBRSI)
        line = ideas.try_older("home", "bbrsi", self._dip(), TODAY)
        self.assertTrue(self._field(line, "try_number") == 1, "the try is not number 1")
        self.assertTrue(self._field(line, "trades") == 297, "the trades are not 297")
        self.assertTrue(
            self._field(line, "above_holding") == "17022.63",
            "the profit above holding is not 17022.63",
        )
        self.assertTrue(
            self._field(line, "outcome") == "good enough", "the try is not good enough"
        )
        self.assertTrue(self._field(line, "settings") == BBRSI, "the settings changed")
        self._approved("listed", strategy="listed.py", settings=LISTED)
        line = ideas.try_older("home", "listed", self._dip(), TODAY)
        self.assertTrue(self._field(line, "trades") == 3, "the trades are not 3")
        self.assertTrue(self._field(line, "outcome") == "failed", "the try passed")
        # 30 trades exactly: good enough with a profit above holding, failed without one
        for case, (share, outcome) in enumerate(((1, "good enough"), (2, "failed"))):
            pairs = {
                "buy": [[2 * k + 1, share] for k in range(30)],
                "sell": [[2 * k + 2, share] for k in range(30)],
            }
            self._approved(f"thirty-{share}", strategy="listed.py", settings=pairs)
            line = ideas.try_older("home", f"thirty-{share}", self._dip(), TODAY)
            with self.subTest(case=case):
                self.assertEqual(self._field(line, "trades"), 30)
                self.assertEqual(self._field(line, "outcome"), outcome)

    def test_every_try_is_counted(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "try_older"), "there is no try_older")
        self._approved("three", strategy="listed.py")
        card = {"buy": [[1, 1]], "sell": [[2, 1]]}
        steps = [
            (None, card, 1, "30.93"),
            (
                {"buy": [[1, 1], [5, 1]]},
                {**card, "buy": [[1, 1], [5, 1]]},
                2,
                "1092.25",
            ),
            (
                {"buy": [[1, 1], [5, 1], [4, 2]]},
                {**card, "buy": [[1, 1], [5, 1], [4, 2]]},
                3,
                "789.42",
            ),
        ]
        dip = self._dip()
        for settings, chosen, number, holding in steps:
            ideas.try_older("home", "three", dip, TODAY, settings=settings)
        tries = [line for line in self._lines() if line["event"] == "try"]
        self.assertTrue(len(tries) == 3, "the record does not hold three tries")
        for line, (settings, chosen, number, holding) in zip(tries, steps):
            with self.subTest(case=number):
                self.assertTrue(self._field(line, "try_number") == number, "a number")
                self.assertTrue(self._field(line, "settings") == chosen, "a setting")
                self.assertTrue(self._field(line, "trades") == number, "a trade count")
                self.assertTrue(
                    self._field(line, "above_holding") == holding, "a holding"
                )
                self.assertTrue(self._field(line, "outcome") == "failed", "a pass")
                file = self._field(line, "file")
                self.assertTrue(file == f"ideas/three/try-{number}.json", "a file")
                path = pathlib.Path("home", file)
                self.assertTrue(path.exists(), "a try file is missing")
                data = json.loads(path.read_text(encoding="utf8"))
                self.assertTrue(
                    len(self._field(data, "trades")) == number, "a file's trades"
                )

    def test_settings_of_a_try(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "try_older"), "there is no try_older")
        self._approved("bbrsi", strategy="bbrsi.py", settings=BBRSI)
        dip = self._dip()
        line = ideas.try_older("home", "bbrsi", dip, TODAY, settings={"rsi_buy": 35})
        self.assertTrue(
            self._field(line, "settings") == {**BBRSI, "rsi_buy": 35},
            "the try did not run with its setting",
        )
        self.assertTrue(self._field(line, "trades") == 418, "the trades are not 418")
        self.assertTrue(
            self._field(line, "above_holding") == "19127.28",
            "the holding is not 19127.28",
        )
        before = self._record_bytes()
        with self.assertRaises(ValueError) as caught:
            ideas.try_older("home", "bbrsi", dip, TODAY, settings={"rsi_low": 35})
        self.assertEqual(str(caught.exception), "bbrsi has no setting rsi_low")
        self.assertTrue(self._record_bytes() == before, "the record changed")
        line = ideas.try_older("home", "bbrsi", dip, TODAY)
        self.assertTrue(self._field(line, "try_number") == 2, "the next try is not 2")
        self._approved(
            "wide", strategy="listed.py", settings=LISTED, shares=SHARES + ["S21"]
        )
        before = self._record_bytes()
        with self.assertRaises(ValueError) as caught:
            ideas.try_older("home", "wide", dip, TODAY)
        self.assertEqual(str(caught.exception), "the prices have no S21")
        self.assertTrue(self._record_bytes() == before, "the record changed")
        # the card's shares in the card's order: share 1 of the listed days is the card's first, S20
        self._approved("back", strategy="listed.py", shares=SHARES[::-1])
        ideas.try_older("home", "back", dip, TODAY)
        trades = json.loads(pathlib.Path("home/ideas/back/try-1.json").read_bytes())
        shares = [trade["share"] for trade in trades["trades"]]
        self.assertTrue(shares == ["S20"], "the try did not take the card's order")
        # bought at the next day's close of S20, the folder's last column
        bought_at = trades["trades"][0]["bought_at"]
        self.assertEqual(bought_at, f"{dip.closes[1, 19]:.2f}")

    def test_no_try_before_approval(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "try_older"), "there is no try_older")
        self._write_card(
            "bbrsi.json", name="bbrsi", strategy="bbrsi.py", settings=BBRSI
        )
        ideas.propose("home", "bbrsi.json", TODAY)
        before = self._record_bytes()
        with self.assertRaises(ValueError) as caught:
            ideas.try_older("home", "bbrsi", self._dip(), TODAY)
        self.assertEqual(str(caught.exception), "bbrsi is not approved")
        self.assertTrue(self._record_bytes() == before, "the record changed")

    def test_a_changed_card(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "try_older"), "there is no try_older")
        self._approved("bbrsi", strategy="bbrsi.py", settings=BBRSI)
        path = pathlib.Path("home/ideas/bbrsi/card.json")
        data = path.read_bytes()
        self.assertTrue(data.count(b"a test of the card") == 1, "the card has no text")
        path.write_bytes(data.replace(b"a test of the card", b"a test of the cart"))
        before = self._record_bytes()
        with self.assertRaises(ValueError) as caught:
            ideas.try_older("home", "bbrsi", self._dip(), TODAY)
        self.assertEqual(
            str(caught.exception), "the card of bbrsi was changed after it was proposed"
        )
        self.assertTrue(self._record_bytes() == before, "the record changed")

    def test_a_cheat_is_refused_for_good(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "try_older"), "there is no try_older")
        self._approved("cheat", strategy="tomorrow.py", settings={})
        reason = (
            "used the future: the decision to buy S01 on 2016-02-15 "
            "changes when later prices are doubled"
        )
        dip = self._dip()
        with self.assertRaises(ValueError) as caught:
            ideas.try_older("home", "cheat", dip, TODAY)
        self.assertEqual(str(caught.exception), "cheat was refused: " + reason)
        last = self._last()
        self.assertTrue(
            self._field(last, "event") == "refused", "the last line is not refused"
        )
        self.assertTrue(
            self._field(last, "reason") == reason, "the refusal's reason changed"
        )
        self.assertTrue(
            all(line["event"] != "try" for line in self._lines()), "a try was recorded"
        )
        self.assertFalse(
            pathlib.Path("home/ideas/cheat/try-1.json").exists(), "a try file was made"
        )
        before = self._record_bytes()
        with self.assertRaises(ValueError) as caught:
            ideas.try_older("home", "cheat", dip, TODAY)
        self.assertEqual(str(caught.exception), "cheat was refused: " + reason)
        self.assertTrue(self._record_bytes() == before, "the record changed")
        with self.assertRaises(ValueError) as caught:
            ideas.lock("home", "cheat", dip, TODAY)
        self.assertEqual(str(caught.exception), "cheat was refused: " + reason)
        self.assertTrue(self._record_bytes() == before, "the record changed")


class LockTest(WorkTest):
    def test_lock_stores_settings_and_fingerprint(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "lock"), "there is no lock")
        dip = self._dip()
        self._approved("bbrsi", strategy="bbrsi.py", settings=BBRSI)
        ideas.try_older("home", "bbrsi", dip, TODAY)
        line = ideas.lock("home", "bbrsi", dip, TODAY)
        self.assertTrue(
            self._field(line, "event") == "locked", "the lock is not locked"
        )
        self.assertTrue(self._field(line, "try_number") == 1, "the lock is not try 1")
        self.assertTrue(self._field(line, "settings") == BBRSI, "the settings changed")
        digest = self._field(line, "fingerprint")
        self.assertTrue(
            isinstance(digest, str)
            and re.fullmatch("[0-9a-f]{64}", digest) is not None,
            "the fingerprint is not 64 hex digits",
        )
        self.assertTrue(
            digest == ideas.fingerprint("bbrsi.py", BBRSI, SHARES, "dip"),
            "the fingerprint is not the strategy's",
        )
        self._approved("pick", strategy="bbrsi.py", settings=BBRSI)
        ideas.try_older("home", "pick", dip, TODAY)
        ideas.try_older(
            "home", "pick", dip, TODAY, settings={"rsi_buy": 35, "band_days": 10000}
        )
        # with no try named, the lock takes the last try, which failed
        with self.assertRaises(ValueError) as caught:
            ideas.lock("home", "pick", dip, TODAY)
        self.assertEqual(str(caught.exception), "try 2 of pick failed: nothing to lock")
        line = ideas.lock("home", "pick", dip, TODAY, try_number=1)
        self.assertTrue(self._field(line, "try_number") == 1, "the lock is not try 1")
        self.assertTrue(
            self._field(line, "settings") == BBRSI, "try 1's settings changed"
        )

    def test_lock_refuses(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "lock"), "there is no lock")
        dip = self._dip()
        self._approved("untried", strategy="bbrsi.py", settings=BBRSI)
        before = self._record_bytes()
        with self.assertRaises(ValueError) as caught:
            ideas.lock("home", "untried", dip, TODAY)
        self.assertEqual(str(caught.exception), "untried has not been tried")
        self.assertTrue(self._record_bytes() == before, "the record changed")
        self._approved("listed", strategy="listed.py", settings=LISTED)
        ideas.try_older("home", "listed", dip, TODAY)
        before = self._record_bytes()
        with self.assertRaises(ValueError) as caught:
            ideas.lock("home", "listed", dip, TODAY)
        self.assertEqual(
            str(caught.exception), "try 1 of listed failed: nothing to lock"
        )
        self.assertTrue(self._record_bytes() == before, "the record changed")
        self._approved("two", strategy="bbrsi.py", settings=BBRSI)
        ideas.try_older("home", "two", dip, TODAY)
        ideas.try_older("home", "two", dip, TODAY, settings={"rsi_buy": 35})
        before = self._record_bytes()
        with self.assertRaises(ValueError) as caught:
            ideas.lock("home", "two", dip, TODAY, try_number=5)
        self.assertEqual(str(caught.exception), "two has no try 5")
        self.assertTrue(self._record_bytes() == before, "the record changed")
        self._approved("changed", strategy="bbrsi.py", settings=BBRSI)
        ideas.try_older("home", "changed", dip, TODAY)
        path = pathlib.Path("home/ideas/changed/card.json")
        path.write_bytes(
            path.read_bytes().replace(b"a test of the card", b"a test of the cart")
        )
        before = self._record_bytes()
        with self.assertRaises(ValueError) as caught:
            ideas.lock("home", "changed", dip, TODAY)
        self.assertEqual(
            str(caught.exception),
            "the card of changed was changed after it was proposed",
        )
        self.assertTrue(self._record_bytes() == before, "the record changed")
        self._approved("locked", strategy="bbrsi.py", settings=BBRSI)
        ideas.try_older("home", "locked", dip, TODAY)
        ideas.lock("home", "locked", dip, TODAY)
        before = self._record_bytes()
        with self.assertRaises(ValueError) as caught:
            ideas.try_older("home", "locked", dip, TODAY)
        self.assertEqual(str(caught.exception), "locked is locked")
        with self.assertRaises(ValueError) as caught:
            ideas.lock("home", "locked", dip, TODAY)
        self.assertEqual(str(caught.exception), "locked is locked")
        self.assertTrue(self._record_bytes() == before, "the record changed")

    def test_fingerprint(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "fingerprint"), "there is no fingerprint")
        pathlib.Path("s.py").write_bytes(b"A = 1\nB = 2\n")
        pathlib.Path("crlf.py").write_bytes(b"A = 1\r\nB = 2\r\n")
        base = ideas.fingerprint("s.py", {"x": 1}, SHARES, "dip")
        self.assertTrue(
            isinstance(base, str) and re.fullmatch("[0-9a-f]{64}", base) is not None,
            "the fingerprint is not 64 hex digits",
        )
        self.assertTrue(
            ideas.fingerprint("crlf.py", {"x": 1}, SHARES, "dip") == base,
            "the crlf file has another fingerprint",
        )
        pathlib.Path("s.py").write_bytes(b"A = 1\nB = 3\n")
        self.assertTrue(
            ideas.fingerprint("s.py", {"x": 1}, SHARES, "dip") != base,
            "a changed digit kept the fingerprint",
        )
        pathlib.Path("s.py").write_bytes(b"A = 1\nB = 2\n")
        self.assertTrue(
            ideas.fingerprint("s.py", {"x": 2}, SHARES, "dip") != base,
            "a changed setting kept the fingerprint",
        )
        self.assertTrue(
            ideas.fingerprint("s.py", {"x": 1}, SHARES[:-1], "dip") != base,
            "a share taken off kept the fingerprint",
        )
        self.assertTrue(
            ideas.fingerprint("s.py", {"x": 1}, SHARES, "pairs") != base,
            "another kind kept the fingerprint",
        )

    def test_the_check_at_the_lock(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "lock"), "there is no lock")
        dip = self._dip()
        self._approved("bbrsi", strategy="bbrsi.py", settings=BBRSI)
        with mock.patch("app.ideas.uses_the_future", return_value=None) as check:
            ideas.try_older("home", "bbrsi", dip, TODAY)
            self.assertTrue(check.call_count == 1, "the first try was not checked once")
            self.assertTrue(
                check.call_args.args[2] == BBRSI, "the first check got other settings"
            )
            self.assertTrue(
                check.call_args.args[1].closes.shape[0] == 2304,
                "the first check was not handed 2304 days",
            )
            ideas.try_older("home", "bbrsi", dip, TODAY, settings={"rsi_buy": 35})
            self.assertTrue(check.call_count == 1, "the second try was checked")
            ideas.lock("home", "bbrsi", dip, TODAY, try_number=2)
            self.assertTrue(check.call_count == 2, "the lock was not checked")
            lock_settings = check.call_args.args[2]
            self.assertTrue(
                lock_settings == {**BBRSI, "rsi_buy": 35},
                "the lock's check got other settings",
            )
            self.assertTrue(
                check.call_args.args[1].closes.shape[0] == 2304,
                "the lock's check was not handed 2304 days",
            )
        self.assertTrue(
            self._field(self._last(), "event") == "locked", "no lock recorded"
        )
        self._approved("late", strategy="bbrsi.py", settings=BBRSI)
        with mock.patch("app.ideas.uses_the_future", return_value=None) as check:
            ideas.try_older("home", "late", dip, TODAY)
            check.return_value = "a reason of the test"
            with self.assertRaises(ValueError) as caught:
                ideas.lock("home", "late", dip, TODAY)
        self.assertEqual(
            str(caught.exception), "late was refused: a reason of the test"
        )
        last = self._last()
        self.assertTrue(
            self._field(last, "event") == "refused", "the last line is not refused"
        )
        self.assertTrue(
            self._field(last, "reason") == "a reason of the test", "the reason changed"
        )
        self.assertTrue(
            all(
                not (line["idea"] == "late" and line["event"] == "locked")
                for line in self._lines()
            ),
            "a lock was recorded for late",
        )


if __name__ == "__main__":
    unittest.main()
