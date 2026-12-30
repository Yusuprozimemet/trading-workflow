"""Day 05, C05.5 and C05.12 to C05.17: the final test on the newer prices, once, and the list of ideas.

Like tests/test_ideas.py, every test works in a temporary folder with invented prices.
"""

import contextlib
import datetime
import io
import json
import pathlib

import numpy as np

from tests.test_ideas import BBRSI, LISTED, ROOT, TODAY, WorkTest

LATER = datetime.date(2026, 12, 31)
# a strategy that breaks once it is handed more than the older days, the way the final test hands it
BREAKS = """
_buy = buy


def buy(close, ind, settings):
    if np.asarray(close).shape[0] > 2304:
        raise RuntimeError("the strategy broke")
    return _buy(close, ind, settings)
"""
CHEAT = "used the future: the decision to buy S01 on 2016-02-15 changes when later prices are doubled"


class FinalWork(WorkTest):
    def _locked(self, name, prices, strategy="bbrsi.py"):
        self._approved(name, strategy=strategy, settings=BBRSI)
        ideas = self._ideas()
        ideas.try_older("home", name, prices, TODAY)
        ideas.lock("home", name, prices, TODAY)


class FinalTest(FinalWork):
    def test_a_final_test_and_its_numbers(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "final"), "there is no final")
        from app.strategy import load
        from app.tester import run
        from app.verdict import above_holding, luck

        dip = self._dip()
        # try 2 is locked, so the final test runs the locked settings, not the card's
        self._approved("bbrsi", strategy="bbrsi.py", settings=BBRSI)
        ideas.try_older("home", "bbrsi", dip, TODAY)
        ideas.try_older("home", "bbrsi", dip, TODAY, settings={"rsi_buy": 35})
        ideas.lock("home", "bbrsi", dip, TODAY)
        line = ideas.final("home", "bbrsi", self._one_day_more(dip), TODAY)
        lines = self._lines()
        self.assertTrue(len(lines) >= 2, "the record is too short")
        opened, verdict = lines[-2], lines[-1]
        self.assertTrue(opened["event"] == "opened", "the record has no opened line")
        self.assertTrue(opened["limit"] == 0.05, "the limit is not 0.05")
        self.assertTrue(opened["opened_before"] == 0, "opened_before is not 0")
        self.assertTrue(verdict["event"] == "verdict", "the record has no verdict")
        self.assertTrue(line == verdict, "the returned line is not the last line")
        first = datetime.date(2024, 11, 1)
        result = run(load("bbrsi.py"), dip, {**BBRSI, "rsi_buy": 35}, first=first)
        plain = run(load("bbrsi.py"), dip, BBRSI, first=first)
        self.assertTrue(len(result.trades) != len(plain.trades), "the settings agree")
        above = above_holding(result, dip)
        chance = luck(above.daily)
        self.assertTrue(verdict["verdict"] == "pass", "the verdict is not pass")
        self.assertTrue(verdict["trades"] == len(result.trades), "trades differ")
        self.assertTrue(
            self._field(verdict, "above_holding") == str(above.profit),
            "above_holding differs",
        )
        self.assertTrue(
            self._field(verdict, "above_holding_costs_doubled")
            == str(above.profit_costs_doubled),
            "above_holding_costs_doubled differs",
        )
        self.assertTrue(
            self._field(verdict, "holding") == str(above.holding.profit),
            "holding differs",
        )
        self.assertTrue(verdict["luck"] == chance, "luck differs")
        self.assertTrue(verdict["limit"] == 0.05, "the verdict's limit is not 0.05")
        self._check_final_file()

    def _one_day_more(self, dip):
        # a day after 2026-12-31, which the final test leaves out
        from app.prices import Prices

        days = list(dip.days) + [datetime.date(2027, 1, 4)]
        closes = np.vstack([dip.closes, dip.closes[-1:] * 2])
        return Prices(dip.seed, dip.kind, days, dip.shares, closes, dip.falls)

    def _check_final_file(self):
        path = pathlib.Path("home/ideas/bbrsi/final.json")
        self.assertTrue(path.exists(), "there is no final.json")
        days = json.loads(path.read_text(encoding="utf8"))["days"]
        self.assertTrue(len(days) > 0, "final.json has no days")
        self.assertTrue(all(day["day"] >= "2024-11-01" for day in days), "an early day")
        self.assertTrue(
            days[0]["day"] == "2024-11-01", "the first day is not 2024-11-01"
        )
        self.assertTrue(
            days[-1]["day"] == "2026-12-31", "the last day is not 2026-12-31"
        )

    def test_the_newer_prices_open_once(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "final"), "there is no final")
        dip = self._dip()
        self._locked("bbrsi", dip)
        ideas.final("home", "bbrsi", dip, TODAY)
        before = self._record_bytes()
        with self.assertRaises(ValueError) as caught:
            ideas.final("home", "bbrsi", dip, LATER)
        self.assertTrue(
            str(caught.exception)
            == "bbrsi opened the newer prices on 2026-12-30: they open once",
            "the second final test has another message",
        )
        self.assertTrue(self._record_bytes() == before, "the record changed")

    def test_final_needs_a_lock(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "final"), "there is no final")
        dip = self._dip()
        # (a) approved and tried, not locked
        self._approved("open", strategy="bbrsi.py", settings=BBRSI)
        ideas.try_older("home", "open", dip, TODAY)
        before = self._record_bytes()
        self._check_final(ideas, "open", dip, "open is not locked", before)
        # (b) the card changed after the lock
        self._locked("edit", dip)
        path = pathlib.Path("home/ideas/edit/card.json")
        data = path.read_bytes()
        self.assertTrue(data.count(b"a test of the card") == 1, "the card has no text")
        path.write_bytes(data.replace(b"a test of the card", b"a test of the cart"))
        before = self._record_bytes()
        self._check_final(
            ideas,
            "edit",
            dip,
            "the card of edit was changed after it was proposed",
            before,
        )
        # (c) a cheat, refused on its first try
        self._approved("cheat", strategy="tomorrow.py", settings={})
        with self.assertRaises(ValueError):
            ideas.try_older("home", "cheat", dip, TODAY)
        before = self._record_bytes()
        self._check_final(ideas, "cheat", dip, "cheat was refused: " + CHEAT, before)
        # (d) never proposed
        before = self._record_bytes()
        self._check_final(ideas, "ghost", dip, "ghost is not in the record", before)

    def _check_final(self, ideas, name, prices, message, before):
        with self.assertRaises(ValueError) as caught:
            ideas.final("home", name, prices, TODAY)
        self.assertTrue(str(caught.exception) == message, "the message differs")
        self.assertTrue(self._record_bytes() == before, "the record changed")

    def test_changed_after_the_lock(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "final"), "there is no final")
        dip = self._dip()
        self._locked("bbrsi", dip)
        data = pathlib.Path("bbrsi.py").read_bytes()
        self.assertTrue(data.count(b'"band_days": 20') == 1, "bbrsi.py has no 20")
        pathlib.Path("bbrsi.py").write_bytes(
            data.replace(b'"band_days": 20', b'"band_days": 21', 1)
        )
        with self.assertRaises(ValueError) as caught:
            ideas.final("home", "bbrsi", dip, TODAY)
        reason = "changed after it was locked: bbrsi.py is not the file that was locked"
        self.assertTrue(
            str(caught.exception) == f"bbrsi was refused: {reason}",
            "the message differs",
        )
        last = self._last()
        self.assertTrue(last["event"] == "refused", "the last line is not refused")
        self.assertTrue(last["reason"] == reason, "the refusal's reason differs")
        self.assertTrue(
            all(line["event"] != "opened" for line in self._lines()),
            "the record has an opened line",
        )
        self.assertFalse(
            pathlib.Path("home/ideas/bbrsi/final.json").exists(),
            "final.json was written",
        )
        # the next idea, with the original text, opens the newer prices at the first limit
        fresh = (ROOT / "strategies" / "bbrsi.py").read_bytes()
        pathlib.Path("fresh.py").write_bytes(fresh)
        self._locked("fresh", dip, strategy="fresh.py")
        ideas.final("home", "fresh", dip, TODAY)
        opened = self._last_opened()
        self.assertTrue(opened["idea"] == "fresh", "the last opened is not fresh")
        self.assertTrue(opened["limit"] == 0.05, "the limit is not 0.05")
        self.assertTrue(opened["opened_before"] == 0, "opened_before is not 0")

    def _last_opened(self):
        opened = [line for line in self._lines() if line["event"] == "opened"]
        self.assertTrue(len(opened) > 0, "the record has no opened line")
        return opened[-1]

    def test_the_limit_halves_with_each_idea(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "final"), "there is no final")
        from app.prices import invent

        dip = self._dip()
        noise = invent(1000, "random")
        self._locked("one", dip)
        got = ideas.final("home", "one", noise, TODAY)
        self.assertTrue(got["verdict"] != "pass", "the random prices passed")
        self._locked("two", dip)
        self.assertTrue(ideas.final("home", "two", dip, TODAY)["verdict"] == "pass")
        self._locked("three", dip)
        ideas.final("home", "three", dip, TODAY)
        lines = self._lines()
        opened = [line for line in lines if line["event"] == "opened"]
        verdicts = [line for line in lines if line["event"] == "verdict"]
        self.assertTrue(len(opened) == 3, "there are not three opened lines")
        self.assertTrue(len(verdicts) == 3, "there are not three verdict lines")
        limits = [line["limit"] for line in opened]
        self.assertTrue(limits == [0.05, 0.025, 0.0125], "the limits do not halve")
        for start, verdict in zip(opened, verdicts):
            self.assertTrue(start["limit"] == verdict["limit"], "a limit differs")
        # its chance of luck, 0.023, passes 0.025 but not 0.0125: the verdict used the halved limit
        self.assertTrue(
            verdicts[2]["verdict"] == "not enough evidence",
            "the third verdict did not use its limit",
        )

    def test_a_final_test_that_breaks_stays_opened(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "final"), "there is no final")
        dip = self._dip()
        bbrsi = (ROOT / "strategies" / "bbrsi.py").read_bytes()
        pathlib.Path("breaks.py").write_bytes(bbrsi + BREAKS.encode("utf8"))
        self._locked("broke", dip, strategy="breaks.py")
        with self.assertRaises(RuntimeError):
            ideas.final("home", "broke", dip, TODAY)
        last = self._last()
        self.assertTrue(last["event"] == "opened", "the last line is not opened")
        self.assertTrue(last["idea"] == "broke", "the opened line is not broke's")
        self.assertTrue(
            all(line["event"] != "verdict" for line in self._lines()),
            "the record has a verdict",
        )
        listing = ideas.ideas("home")
        self.assertTrue(
            "broke: opened, no verdict, tries: 1" in listing, "broke is not listed"
        )
        before = self._record_bytes()
        with self.assertRaises(ValueError) as caught:
            ideas.final("home", "broke", dip, LATER)
        self.assertTrue(
            str(caught.exception)
            == "broke opened the newer prices on 2026-12-30: they open once",
            "the second final test has another message",
        )
        self.assertTrue(self._record_bytes() == before, "the record changed")
        self._locked("next", dip)
        ideas.final("home", "next", dip, TODAY)
        opened = self._last_opened()
        self.assertTrue(opened["idea"] == "next", "the last opened is not next")
        self.assertTrue(opened["limit"] == 0.025, "the limit is not 0.025")

    def test_newer_prices_not_complete(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "final"), "there is no final")
        from app.prices import Prices

        dip = self._dip()
        self._locked("bbrsi", dip)
        short = Prices(
            dip.seed, dip.kind, dip.days[:-1], dip.shares, dip.closes[:-1], dip.falls
        )
        before = self._record_bytes()
        self._check_final(
            ideas,
            "bbrsi",
            short,
            "the newer prices end on 2026-12-30: they are not complete",
            before,
        )
        none = Prices(dip.seed, dip.kind, [], dip.shares, dip.closes[:0], dip.falls)
        message = "the newer prices end on no day: they are not complete"
        self._check_final(ideas, "bbrsi", none, message, before)
        lacking = Prices(
            dip.seed, dip.kind, dip.days, dip.shares[:-1], dip.closes[:, :-1], dip.falls
        )
        self._check_final(ideas, "bbrsi", lacking, "the prices have no S20", before)
        self.assertFalse(
            pathlib.Path("home/ideas/bbrsi/final.json").exists(),
            "final.json was written",
        )


class ListTest(FinalWork):
    def _six_ideas(self, ideas):
        dip = self._dip()
        self._write_card("one.json", name="one")
        ideas.propose("home", "one.json", TODAY)
        self._approved("two")
        self._approved("three", settings=LISTED)
        ideas.try_older("home", "three", dip, TODAY)
        ideas.try_older("home", "three", dip, TODAY)
        self._approved("four", strategy="tomorrow.py", settings={})
        with self.assertRaises(ValueError):
            ideas.try_older("home", "four", dip, TODAY)
        self._locked("five", dip)
        self._locked("six", dip)
        ideas.final("home", "six", dip, TODAY)

    def test_every_idea_is_listed(self):
        ideas = self._ideas()
        self.assertTrue(hasattr(ideas, "ideas"), "there is no ideas")
        self._six_ideas(ideas)
        expected = [
            "one: proposed, tries: 0",
            "two: approved, tries: 0",
            "three: failed, tries: 2",
            "four: refused: " + CHEAT + ", tries: 0",
            "five: locked, tries: 1",
            "six: pass, tries: 1",
        ]
        self.assertTrue(
            ideas.ideas("home") == expected, "the list is not the six ideas"
        )
        from app.__main__ import main

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(["idea", "list", "--home", "home"])
        self.assertTrue(code == 0, "the list command did not return 0")
        self.assertTrue(
            out.getvalue().splitlines() == expected, "the command prints another list"
        )
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(["idea", "list", "--home", str(ROOT / "home")])
        self.assertTrue(code == 1, "a home in the repository was not refused")
        shown = f"{ROOT / 'home'} is inside the repository: the record of ideas stays outside it\n"
        self.assertTrue(out.getvalue() == shown, "the refusal is not printed")


class CommandTest(FinalWork):
    HOME = ("--home", "home")
    DAY = ("--today", "2027-01-04")

    def _dip_folder(self):
        from app.prices import invent, save

        save(invent(5000, "dip"), "dip")

    def _word(self, *args):
        from app.__main__ import main

        out = io.StringIO()
        try:
            with (
                contextlib.redirect_stdout(out),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                code = main(["idea", *args])
        except SystemExit:
            self.fail(f"app knows no idea {args[0]}")
        return code, out.getvalue()

    def test_idea_from_card_to_verdict(self):
        self._dip_folder()
        self._write_card(
            "bbrsi.json", name="bbrsi", strategy="bbrsi.py", settings=BBRSI
        )
        steps = [
            (["propose", "bbrsi.json"], "bbrsi: proposed, line 1 of the record\n"),
            (["approve", "bbrsi"], "bbrsi: approved, line 2 of the record\n"),
            (
                ["try", "bbrsi", "--prices", "dip", "--settings", "rsi_buy=35"],
                "bbrsi: try 1 good enough, line 3 of the record\n",
            ),
            (
                ["lock", "bbrsi", "--prices", "dip", "--try", "1"],
                "bbrsi: locked, line 4 of the record\n",
            ),
            (
                ["final", "bbrsi", "--prices", "dip"],
                "bbrsi: pass, line 6 of the record\n",
            ),
        ]
        for args, printed in steps:
            code, out = self._word(*args, *self.HOME, *self.DAY)
            self.assertTrue(code == 0, f"{args[0]} did not exit 0")
            self.assertTrue(out == printed, f"{args[0]} printed another line")
        code, out = self._word(
            "final", "bbrsi", "--prices", "dip", *self.HOME, *self.DAY
        )
        self.assertTrue(code == 1, "a second final did not exit 1")
        self.assertTrue(
            out == "bbrsi opened the newer prices on 2027-01-04: they open once\n",
            "a second final printed another line",
        )
        lines = self._lines()
        self.assertTrue(len(lines) == 6, "the record does not hold 6 lines")
        for line in lines:
            self.assertTrue(
                self._field(line, "day") == "2027-01-04", "a day is not --today"
            )
        settings = self._field(lines[2], "settings")
        rsi_buy = self._field(settings, "rsi_buy")
        self.assertTrue(
            rsi_buy == 35 and isinstance(rsi_buy, int),
            "the setting was not read as JSON",
        )
        self.assertTrue(
            self._field(lines[3], "try_number") == 1, "the lock has no try 1"
        )

    def test_a_changed_record_stops_every_word(self):
        self._dip_folder()
        self._write_card(
            "bbrsi.json", name="bbrsi", strategy="bbrsi.py", settings=BBRSI
        )
        steps = [
            ["propose", "bbrsi.json"],
            ["approve", "bbrsi"],
            ["try", "bbrsi", "--prices", "dip", "--settings", "rsi_buy=35"],
            # try 2 runs without --today, and the lock names try 1, not the last try
            ["try", "bbrsi", "--prices", "dip"],
            ["lock", "bbrsi", "--prices", "dip", "--try", "1"],
        ]
        for number, args in enumerate(steps, start=1):
            day = () if number == 4 else self.DAY
            code, _ = self._word(*args, *self.HOME, *day)
            self.assertTrue(code == 0, f"{args[0]} did not exit 0")
        lines = self._lines()
        today = datetime.date.today().isoformat()
        self.assertTrue(lines[3]["day"] == today, "a step without --today is not today")
        self.assertTrue(lines[4]["try_number"] == 1, "lock did not take the try named")
        path = pathlib.Path("home") / "record.jsonl"
        text = path.read_bytes()
        self.assertTrue(
            text.count(b'"trades": 418') == 1, "line 3 does not hold 418 trades"
        )
        path.write_bytes(text.replace(b'"trades": 418', b'"trades": 419'))
        broken = path.read_bytes()
        self._write_card("other.json", name="other")
        cases = [
            ("propose", ["other.json"]),
            ("approve", ["bbrsi"]),
            ("try", ["bbrsi", "--prices", "dip"]),
            ("lock", ["bbrsi", "--prices", "dip"]),
            ("final", ["bbrsi", "--prices", "dip"]),
            ("list", []),
        ]
        for word, args in cases:
            with self.subTest(case=word):
                code, out = self._word(word, *args, *self.HOME)
                self.assertTrue(code == 1, f"{word} did not exit 1")
                self.assertTrue(
                    out == "record.jsonl: the chain breaks at line 4\n",
                    f"{word} did not stop at the broken chain",
                )
                self.assertTrue(
                    path.read_bytes() == broken, f"{word} wrote to the record"
                )
