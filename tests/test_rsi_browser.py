"""Day 15: the big chart's levels and names, drawn in a real browser (C15.7)."""

import json
import pathlib
import tempfile
import unittest

from app import ideas, prices
from app.strategy import load
from tests.test_browser import _browser, _drawn_of, _open, _pairs_home
from tests.test_chart import NAME, TODAY, _get
from tests.test_figure import _serve
from tests.test_rsi_panel import bbrsi_copy


def _copy_port(test, panel):
    # the copy of BBRSI as a dip idea on the invented prices, served with its folder; the folder outlives the server
    directory = tempfile.TemporaryDirectory()
    test.addCleanup(directory.cleanup)
    tmp = pathlib.Path(directory.name)
    home = tmp / "home"
    home.mkdir()
    folder = tmp / "prices"
    folder.mkdir()
    strategy = bbrsi_copy(tmp, panel=panel)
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
    return _serve(test, str(home), str(folder))


def _drawn(test, browser, port, path):
    # the drawn part of a page, which must say what each part's names and levels are
    drawn = _drawn_of(test, _open(test, browser, path, port))
    test.assertTrue("names" in drawn, "drawn has no names")
    test.assertTrue("levels" in drawn, "drawn has no levels")
    return drawn


class RsiBrowserTest(unittest.TestCase):
    def test_the_names_and_the_levels(self):
        browser = _browser(self)
        page = f"/chart/{NAME}/final/S01"

        port = _copy_port(self, panel=True)
        drawn = _drawn(self, browser, port, page)
        self.assertEqual(drawn["panes"], 2, "copy: the chart has not two panes")
        self.assertEqual(
            drawn["names"],
            [["price", "lower", "upper"], ["rsi"]],
            "copy: the names are not the lines'",
        )
        self.assertEqual(
            drawn["levels"],
            [{"title": "rsi_buy", "price": 30}, {"title": "rsi_sell", "price": 70}],
            "copy: the levels are not 30 and 70",
        )

        port = _copy_port(self, panel=False)
        drawn = _drawn(self, browser, port, page)
        self.assertEqual(drawn["panes"], 1, "no panel: the chart has not one pane")
        self.assertEqual(
            drawn["names"],
            [["price", "lower", "upper"]],
            "no panel: the names are not the lines'",
        )
        self.assertEqual(drawn["levels"], [], "no panel: the chart has levels")

        home, folder = _pairs_home(self)
        port = _serve(self, str(home), str(folder))
        share = next(iter(prices.SHARES))
        path = f"/chart/pairs-idea/final/{share}"
        drawn = _drawn(self, browser, port, path)
        status, _, body = _get(port, path + ".json")
        self.assertEqual(status, 200, "pairs: the data does not answer 200")
        data = json.loads(body)
        self.assertIn("lines", data, "pairs: the data has no lines")
        self.assertIn("panel", data, "pairs: the data has no panel")
        self.assertEqual(len(drawn["names"]), 2, "pairs: the names are not two parts")
        self.assertEqual(
            drawn["names"][0],
            [line["name"] for line in data["lines"]],
            "pairs: the names of the lines are not the lines'",
        )
        self.assertEqual(
            drawn["names"][1],
            [line["name"] for line in data["panel"]],
            "pairs: the names of the panel are not the panel's",
        )
        self.assertEqual(len(drawn["names"][1]), 4, "pairs: the panel has not 4 names")
        self.assertEqual(drawn["levels"], [], "pairs: the chart has levels")


if __name__ == "__main__":
    unittest.main()
