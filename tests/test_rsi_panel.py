"""Day 15: LEVELS, the levels in the data, and a dip idea drawn from one file (C15.1-C15.3)."""

import json
import pathlib
import tempfile
import unittest

from app import ideas, prices
from app.points import points
from app.strategy import load
from app.tester import run
from tests.test_chart import NAME, TODAY, _get
from tests.test_figure import _serve

ROOT = pathlib.Path(__file__).resolve().parent.parent
BBRSI = ROOT / "strategies" / "bbrsi.py"


def bbrsi_copy(directory, panel=True, settings_line=None):
    # a copy of bbrsi.py with its PANEL and LEVELS lines set here, so each test says what it changes
    text = BBRSI.read_text(encoding="utf8")
    lines = [
        line
        for line in text.splitlines(keepends=True)
        if not line.startswith(("PANEL =", "LEVELS ="))
    ]
    if panel:
        at = next(i for i, line in enumerate(lines) if line.startswith("CHART ="))
        lines[at + 1 : at + 1] = [
            'PANEL = ["rsi"]\n',
            'LEVELS = ["rsi_buy", "rsi_sell"]\n',
        ]
    text = "".join(lines)
    if settings_line is not None:
        assert text.count('"rsi_buy": 30,') == 1
        text = text.replace('"rsi_buy": 30,', settings_line)
    path = pathlib.Path(directory) / "bbrsi_copy.py"
    path.write_bytes(text.encode("utf8"))
    return path


class LevelsTest(unittest.TestCase):
    def test_the_levels_of_a_file(self):
        for path in [
            ROOT / "strategies" / "pairs.py",
            ROOT / "strategies" / "macd.py",
            ROOT / "tests" / "strategies" / "listed.py",
        ]:
            with self.subTest(file=path.name):
                s = load(path)
                self.assertTrue(hasattr(s, "levels"), "a Strategy has no levels")
                self.assertEqual(s.levels, [], path.name)
        with tempfile.TemporaryDirectory() as tmp:
            s = load(bbrsi_copy(tmp))
            self.assertTrue(hasattr(s, "levels"), "a Strategy has no levels")
            self.assertEqual(s.levels, ["rsi_buy", "rsi_sell"])

    def test_levels_that_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = bbrsi_copy(tmp)
            self.assertTrue(hasattr(load(path), "levels"), "a Strategy has no levels")
            plain = path.read_bytes().decode("utf8")
            levels = 'LEVELS = ["rsi_buy", "rsi_sell"]'
            # each case: its label, the file's text, the refusal's sentence
            cases = [
                (
                    'LEVELS = "rsi_buy"',
                    plain.replace(levels, 'LEVELS = "rsi_buy"'),
                    "<file>: LEVELS must be a list of names",
                ),
                (
                    "LEVELS = [30]",
                    plain.replace(levels, "LEVELS = [30]"),
                    "<file>: LEVELS must be a list of names",
                ),
                (
                    'LEVELS = ["rsi_low"]',
                    plain.replace(levels, 'LEVELS = ["rsi_low"]'),
                    "<file>: LEVELS names rsi_low, which is no setting",
                ),
                (
                    "LEVELS with no PANEL",
                    bbrsi_copy(tmp, panel=False).read_bytes().decode("utf8")
                    + levels
                    + "\n",
                    "<file>: LEVELS needs a PANEL",
                ),
            ]
            for source in ['"30"', "[30]", "None", "True", 'float("inf")']:
                line = '"rsi_buy": ' + source + ","
                text = bbrsi_copy(tmp, settings_line=line).read_bytes().decode("utf8")
                want = "<file>: LEVELS names rsi_buy, which is no number"
                cases.append((f"rsi_buy {source}", text, want))
            for label, text, want in cases:
                with self.subTest(case=label):
                    path.write_bytes(text.encode("utf8"))
                    with self.assertRaises(ValueError, msg=label) as caught:
                        load(path)
                    self.assertEqual(
                        str(caught.exception).replace(str(path), "<file>"), want
                    )

    def test_the_levels_are_the_tests_settings(self):
        invented = prices.invent(5000, "dip")
        with tempfile.TemporaryDirectory() as tmp:
            copy = load(bbrsi_copy(tmp))
            result = run(copy, invented, copy.settings).to_dict()
            data = points(invented, copy, copy.settings, result, "S01")
            self.assertTrue("levels" in data, "no data has levels")
            self.assertEqual(
                data["levels"],
                [
                    {"name": "rsi_buy", "value": 30.0},
                    {"name": "rsi_sell", "value": 70.0},
                ],
            )
            settings = {**copy.settings, "rsi_buy": 35}
            result35 = run(copy, invented, settings).to_dict()
            data35 = points(invented, copy, settings, result35, "S01")
            self.assertTrue("levels" in data35, "no data has levels")
            self.assertEqual(
                data35["levels"],
                [
                    {"name": "rsi_buy", "value": 35.0},
                    {"name": "rsi_sell", "value": 70.0},
                ],
            )
        listed = load(ROOT / "tests" / "strategies" / "listed.py")
        result = run(listed, invented, listed.settings).to_dict()
        data = points(invented, listed, listed.settings, result, "S01")
        self.assertFalse(
            "levels" in data, "a strategy with no levels has levels in its data"
        )

    def test_a_dip_idea_needs_one_file(self):
        # the folder outlives the server: cleanups run last in, first out
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        tmp = pathlib.Path(directory.name)
        home = tmp / "home"
        home.mkdir()
        folder = tmp / "prices"
        folder.mkdir()
        strategy = bbrsi_copy(tmp)
        card = {
            "name": NAME,
            "kind": "dip",
            "rule": "buy when the price falls below the lower band",
            "reason": "an invented reason",
            "strategy": str(strategy),
            "settings": load(strategy).settings,
            "shares": ["S01", "S02"],
        }
        card_file = tmp / "new-idea.json"
        card_file.write_bytes(json.dumps(card).encode("utf8"))
        p = prices.invent(5000, "dip")
        ideas.propose(home, card_file, TODAY)
        ideas.approve(home, NAME, TODAY)
        ideas.try_older(home, NAME, p, TODAY)
        ideas.lock(home, NAME, p, TODAY)
        ideas.final(home, NAME, p, TODAY)
        prices.save(p, folder)
        (folder / "S02.csv").unlink()
        port = _serve(self, str(home), str(folder))
        statuses = [
            _get(port, f"/idea/{NAME}/final/S01.svg")[0],
            _get(port, f"/chart/{NAME}/final/S01.json")[0],
        ]
        self.assertTrue(
            statuses == [200, 200], f"the drawing and the data answer {statuses}"
        )
