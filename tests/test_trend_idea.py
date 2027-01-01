"""Day 12, C12.7: a trend idea through the idea workflow and its final test, judged as a dip idea.

Every test works in a temporary folder, with invented prices.
"""

import datetime
import pathlib

from tests.test_ideas import BBRSI, ROOT, SHARES, TODAY, WorkTest

TREND_SETTINGS = {"fast": 12, "slow": 26, "signal": 9}
FIRST_NEWER = datetime.date(2024, 11, 1)


class TrendIdeaTest(WorkTest):
    def setUp(self):
        super().setUp()
        for name in ("macd.py", "pairs.py"):
            strategy = (ROOT / "strategies" / name).read_bytes()
            pathlib.Path(name).write_bytes(strategy)

    def _prices(self):
        from app.trend_prices import invent_trend

        return invent_trend(5000)

    def _trend_approved(self, name):
        self._write_card(
            f"{name}.json",
            name=name,
            kind="trend",
            strategy="macd.py",
            settings=TREND_SETTINGS,
            shares=SHARES,
            rule="buy when the MACD line crosses above its signal line",
            reason="a test of a trend card",
        )
        ideas = self._ideas()
        ideas.propose("home", f"{name}.json", TODAY)
        ideas.approve("home", name, TODAY)

    def _trend_to_final(self, name, prices):
        self._trend_approved(name)
        ideas = self._ideas()
        try_line = ideas.try_older("home", name, prices, TODAY)
        ideas.lock("home", name, prices, TODAY)
        return try_line, ideas.final("home", name, prices, TODAY)

    def test_judged_as_a_dip_idea(self):
        from app.ideas import LAST_NEWER, _cut, _older
        from app.strategy import load
        from app.tester import run
        from app.verdict import above_holding, luck

        prices = self._prices()
        try_line, verdict_line = self._trend_to_final("trend-one", prices)

        older = _older(prices, SHARES)
        result = run(load("macd.py"), older, TREND_SETTINGS)
        above = above_holding(result, older)
        self.assertTrue(
            try_line["trades"] == len(result.trades), "the try's trades differ"
        )
        self.assertTrue(
            self._field(try_line, "above_holding") == str(above.profit),
            "the try's above_holding differs",
        )

        newer = _cut(prices, SHARES, LAST_NEWER)
        result = run(load("macd.py"), newer, TREND_SETTINGS, first=FIRST_NEWER)
        above = above_holding(result, newer)
        self.assertTrue(
            self._field(verdict_line, "trades") == len(result.trades),
            "the verdict's trades differ",
        )
        self.assertTrue(
            self._field(verdict_line, "above_holding") == str(above.profit),
            "the verdict's above_holding differs",
        )
        self.assertTrue(
            self._field(verdict_line, "above_holding_costs_doubled")
            == str(above.profit_costs_doubled),
            "above_holding_costs_doubled differs",
        )
        self.assertTrue(
            self._field(verdict_line, "holding") == str(above.holding.profit),
            "holding differs",
        )
        self.assertTrue(
            self._field(verdict_line, "luck") == luck(above.daily),
            "luck differs",
        )
        self.assertTrue(self._field(verdict_line, "limit") == 0.05, "limit differs")

    def test_the_third_idea(self):
        from app.pair_prices import invent_pairs

        # a dip idea and a pairs idea come first, so the trend idea is the third opened
        self._approved("bbrsi", strategy="bbrsi.py", settings=BBRSI)
        ideas = self._ideas()
        ideas.try_older("home", "bbrsi", self._dip(), TODAY)
        ideas.lock("home", "bbrsi", self._dip(), TODAY)
        ideas.final("home", "bbrsi", self._dip(), TODAY)
        self._write_card(
            "pairs-one.json",
            name="pairs-one",
            kind="pairs",
            strategy="pairs.py",
            settings={"days": 60, "wide": 2.0},
            shares=SHARES,
            rule="buy the gap back",
            reason="a test of a pairs card",
        )
        ideas.propose("home", "pairs-one.json", TODAY)
        ideas.approve("home", "pairs-one", TODAY)
        pairs = invent_pairs(5000, "good")
        ideas.try_older("home", "pairs-one", pairs, TODAY)
        ideas.lock("home", "pairs-one", pairs, TODAY)
        ideas.final("home", "pairs-one", pairs, TODAY)

        self._trend_to_final("trend-one", self._prices())
        lines = self._lines()
        opened = [
            x for x in lines if x["idea"] == "trend-one" and x["event"] == "opened"
        ]
        self.assertEqual(len(opened), 1, "trend-one has no one opened line")
        self.assertTrue(
            opened[0]["opened_before"] == 2, "two ideas opened before, not 2"
        )
        verdicts = [
            x for x in lines if x["idea"] == "trend-one" and x["event"] == "verdict"
        ]
        self.assertEqual(len(verdicts), 1, "trend-one has no one verdict line")
        self.assertTrue(verdicts[0]["limit"] == 0.0125, "the trend limit is not 0.0125")
