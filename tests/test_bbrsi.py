"""Day 06, C06.10: BBRSI's card, the idea that the maintainer believes in most.

The card is read from the repository and the test uses no prices. It imports the app
inside itself, so that a missing module fails the test and not the run.
"""

import datetime
import json
import os
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SETTINGS = (
    ("band_days", "int", 20),
    ("band_width", "float", 2.0),
    ("rsi_days", "int", 14),
    ("rsi_buy", "int", 30),
    ("rsi_sell", "int", 70),
)


class BbrsiCardTest(unittest.TestCase):
    def test_the_card(self):
        from app import ideas
        from app.shares import TWENTY

        old = os.getcwd()
        self.addCleanup(os.chdir, old)
        os.chdir(ROOT)
        self.assertTrue(
            pathlib.Path("ideas/bbrsi.json").is_file(), "there is no ideas/bbrsi.json"
        )
        card = json.loads(pathlib.Path("ideas/bbrsi.json").read_text(encoding="utf8"))
        self.assertEqual(card["kind"], "dip")
        self.assertEqual(card["strategy"], "strategies/bbrsi.py")
        self.assertEqual(
            list(card["settings"]),
            ["band_days", "band_width", "rsi_days", "rsi_buy", "rsi_sell"],
        )
        for key, kind, want in SETTINGS:
            value = card["settings"][key]
            self.assertEqual((key, type(value).__name__, value), (key, kind, want))
        self.assertIsInstance(card["shares"], list)
        self.assertEqual(len(card["shares"]), len(TWENTY))
        for i in range(len(TWENTY)):
            self.assertEqual((i, card["shares"][i]), (i, TWENTY[i]))
        for field in ("rule", "reason"):
            self.assertIsInstance(card[field], str)
            self.assertTrue(card[field].strip())
        with tempfile.TemporaryDirectory() as home:
            ideas.propose(home, "ideas/bbrsi.json", datetime.date(2026, 12, 30))
            self.assertTrue(pathlib.Path(home, "ideas", "bbrsi", "card.json").is_file())
