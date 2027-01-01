"""Day 11, C11.7 to C11.9: a pairs idea through the idea workflow, its final test and its page.

Every test works in a temporary folder, with invented prices.
"""

import datetime
import itertools
import json
import pathlib

from tests import test_page, test_summary, test_trades
from tests.test_ideas import BBRSI, ROOT, SHARES, TODAY, WorkTest

PAIRS_PASS_MARK = (
    "good enough with 30 pairs or more and a profit after costs on the older prices"
)
PAIRS_SETTINGS = {"days": 60, "wide": 2.0}
FIRST_NEWER = datetime.date(2024, 11, 1)


def _table(body, part):
    """The text of one part's table, from its data-part to the end of the table."""
    start = body.index(f'data-part="{part}"')
    return body[start : body.index("</table>", start)]


class PairsIdeaTest(WorkTest):
    def setUp(self):
        super().setUp()
        strategy = (ROOT / "strategies" / "pairs.py").read_bytes()
        pathlib.Path("pairs.py").write_bytes(strategy)

    def _prices(self):
        from app.pair_prices import invent_pairs

        return invent_pairs(5000, "good")

    def _pairs_approved(self, name):
        self._write_card(
            f"{name}.json",
            name=name,
            kind="pairs",
            strategy="pairs.py",
            settings=PAIRS_SETTINGS,
            shares=SHARES,
            rule="buy the gap back",
            reason="a test of a pairs card",
        )
        ideas = self._ideas()
        ideas.propose("home", f"{name}.json", TODAY)
        ideas.approve("home", name, TODAY)

    def _pairs_to_final(self, name, prices):
        self._pairs_approved(name)
        ideas = self._ideas()
        try_line = ideas.try_older("home", name, prices, TODAY)
        ideas.lock("home", name, prices, TODAY)
        return try_line, ideas.final("home", name, prices, TODAY)

    def _dip_to_final(self):
        self._approved("bbrsi", strategy="bbrsi.py", settings=BBRSI)
        ideas = self._ideas()
        ideas.try_older("home", "bbrsi", self._dip(), TODAY)
        ideas.lock("home", "bbrsi", self._dip(), TODAY)
        return ideas.final("home", "bbrsi", self._dip(), TODAY)

    def _served(self):
        s = test_page._start(self, pathlib.Path("home").absolute())
        return s.server_address[1]

    def _page(self, port, name):
        status, body = test_page._ask(port, "GET", f"/idea/{name}", f"127.0.0.1:{port}")
        self.assertTrue(status == 200, f"the page of {name} does not answer 200")
        return body

    def test_a_try_counts_pairs_and_profit(self):
        from app import strategy, tester

        self._pairs_approved("pairs-one")
        stored = json.loads(
            pathlib.Path("home/ideas/pairs-one/card.json").read_text(encoding="utf8")
        )
        self.assertIn("pass_mark", stored)
        self.assertTrue(
            stored["pass_mark"] == PAIRS_PASS_MARK,
            "the stored pass mark is not the pairs one",
        )
        prices = self._prices()
        line = self._ideas().try_older("home", "pairs-one", prices, TODAY)
        older = self._ideas()._older(prices, SHARES)
        result = tester.run(strategy.load("pairs.py"), older, PAIRS_SETTINGS)
        pairs = sum(1 for trade in result.trades if trade.side == "short")
        self.assertTrue(pairs != len(result.trades), "the pairs are all the trades")
        self.assertIn("trades", line)
        self.assertEqual(line["trades"], pairs)
        self.assertIn("profit", line)
        self.assertTrue(
            line["profit"] == str(result.profit), "the try's profit is not the run's"
        )
        self.assertTrue("above_holding" not in line, "a pairs try has above_holding")
        expected = "good enough" if pairs >= 30 and result.profit > 0 else "failed"
        self.assertIn("outcome", line)
        self.assertTrue(line["outcome"] == expected, "the outcome is not the rule's")
        # pinned: the outcome these invented prices give
        self.assertTrue(line["outcome"] == "good enough", "the pinned outcome changed")

    def test_a_try_that_fails(self):
        # each half of the rule on its own: 8 pairs with a profit, then 337 pairs with a loss
        from app.pair_prices import invent_pairs

        ideas = self._ideas()
        self._pairs_approved("pairs-one")
        line = ideas.try_older(
            "home", "pairs-one", self._prices(), TODAY, settings={"wide": 3.5}
        )
        self.assertTrue(line["trades"] < 30, "the try has 30 pairs or more")
        self.assertTrue(float(line["profit"]) > 0, "the try has no profit")
        self.assertEqual(line["outcome"], "failed")
        self._pairs_approved("pairs-two")
        line = ideas.try_older("home", "pairs-two", invent_pairs(1000, "random"), TODAY)
        self.assertTrue(line["trades"] >= 30, "the try has fewer than 30 pairs")
        self.assertTrue(float(line["profit"]) < 0, "the try has a profit")
        self.assertEqual(line["outcome"], "failed")

    def test_a_kind_the_page_does_not_know(self):
        # a kind that is not text, or not one of the page's, is shown as a dip idea's
        from app import by_kind

        for kind in (["pairs"], "trend", None):
            with self.subTest(kind=kind):
                self.assertEqual(by_kind.kind({"kind": kind}), "dip")
        self.assertEqual(by_kind.kind({"kind": "pairs"}), "pairs")

    def test_the_final_test(self):
        from app import strategy, tester, verdict

        prices = self._prices()
        _, line = self._pairs_to_final("pairs-one", prices)
        result = tester.run(
            strategy.load("pairs.py"),
            prices,
            PAIRS_SETTINGS,
            first=FIRST_NEWER,
        )
        pairs = sum(1 for trade in result.trades if trade.side == "short")
        values = [d.value for d in result.days]
        start = result.amount * 20
        daily = [values[0] - start] + [b - a for a, b in itertools.pairwise(values)]
        chance = verdict.luck(daily)
        got = verdict.verdict(
            pairs, result.profit, result.profit_costs_doubled, chance, 0.05
        )
        keys = set(line) - {"number", "idea", "event", "day", "prev"}
        self.assertTrue(
            keys
            == {
                "verdict",
                "trades",
                "profit",
                "profit_costs_doubled",
                "luck",
                "limit",
                "file",
            },
            "the verdict line does not hold the pairs fields",
        )
        self.assertEqual(line["trades"], pairs)
        self.assertTrue(
            line["profit"] == str(result.profit), "the profit is not the run's"
        )
        self.assertTrue(
            line["profit_costs_doubled"] == str(result.profit_costs_doubled),
            "the profit with costs doubled is not the run's",
        )
        self.assertTrue(line["luck"] == chance, "the luck is not the daily's")
        self.assertEqual(line["limit"], 0.05)
        self.assertTrue(line["verdict"] == got, "the verdict is not the rule's")
        self.assertTrue(
            self._last() == line, "the verdict is not the record's last line"
        )

    def test_one_limit_for_every_kind(self):
        self._dip_to_final()
        _, _ = self._pairs_to_final("pairs-one", self._prices())
        lines = self._lines()
        verdicts = [
            line
            for line in lines
            if line["idea"] == "pairs-one" and line["event"] == "verdict"
        ]
        self.assertEqual(len(verdicts), 1)
        self.assertIn("limit", verdicts[0])
        self.assertTrue(verdicts[0]["limit"] == 0.025, "the pairs limit is not 0.025")
        opened = [
            line
            for line in lines
            if line["idea"] == "pairs-one" and line["event"] == "opened"
        ]
        self.assertEqual(len(opened), 1)
        self.assertIn("opened_before", opened[0])
        self.assertTrue(
            opened[0]["opened_before"] == 1, "one idea opened before, not 1"
        )

    def test_the_page_of_a_pairs_idea(self):
        prices = self._prices()
        self._dip_to_final()
        try_line, final_line = self._pairs_to_final("pairs-one", prices)
        port = self._served()
        body = self._page(port, "pairs-one")
        self._final_and_try_rows(body, try_line, final_line)
        self._summary_cards(body, final_line)
        self._trades_list(body, final_line)
        self._table_labels(body)
        self._dip_page(self._page(port, "bbrsi"))

    def _final_and_try_rows(self, body, try_line, final_line):
        parts = test_page._parts(body)
        self.assertIn("final", parts)
        final = parts["final"]
        for field in ("profit", "profit_costs_doubled"):
            self.assertIn(field, final)
            self.assertTrue(
                final[field] == final_line[field],
                f"the final table's {field} is not the verdict line's",
            )
        for field in ("above_holding", "above_holding_costs_doubled", "holding"):
            self.assertTrue(field not in final, f"the final table has {field}")
        self.assertIn("trades", final)
        self.assertTrue(
            final["trades"] == str(final_line["trades"]),
            "the final table's trades is not the verdict line's",
        )
        self.assertIn("try 1", parts)
        self.assertIn("profit", parts["try 1"])
        self.assertTrue(
            parts["try 1"]["profit"] == try_line["profit"],
            "the try's row has another profit",
        )
        self.assertTrue(
            "above_holding" not in parts["try 1"], "a pairs try's row has above_holding"
        )

    def _summary_cards(self, body, final_line):
        summary, seen = test_summary._summary(body)
        self.assertTrue(seen, "the page has no summary")
        cards = summary.cards
        self.assertEqual(len(cards), 6)
        self.assertTrue(
            [card["field"] for card in cards]
            == ["verdict", "trades", "profit", "profit_costs_doubled", "luck", "limit"],
            "the summary's cards are not the pairs fields",
        )
        self.assertTrue(
            [card["label"] for card in cards]
            == [
                "Verdict",
                "Pairs",
                "Profit after costs",
                "Profit, costs doubled",
                "Chance of luck",
                "Limit for luck",
            ],
            "the summary's labels are not the pairs labels",
        )
        from app import words

        self.assertTrue(
            cards[2]["value"] == words.money(final_line["profit"]),
            "the summary's profit is not money",
        )
        self.assertTrue(
            cards[3]["value"] == words.money(final_line["profit_costs_doubled"]),
            "the summary's profit with costs doubled is not money",
        )

    def _trades_list(self, body, final_line):
        trade_parts = test_trades._parts_of(body).parts
        named = [part for part in trade_parts if part["part"] == "trades-final"]
        self.assertEqual(len(named), 1)
        rows = named[0]["rows"]
        self.assertTrue(all("side" in row for row in rows), "a final trade has no side")
        shorts = sum(1 for row in rows if row["side"] == "short")
        longs = sum(1 for row in rows if row["side"] == "long")
        self.assertTrue(
            shorts == final_line["trades"], "the short trades are not the pairs"
        )
        self.assertTrue(
            longs == final_line["trades"], "the long trades are not the pairs"
        )
        self.assertTrue(
            named[0]["summary"] == f"final: {2 * final_line['trades']} trades",
            "the final part's summary is not twice the pairs",
        )
        self.assertTrue("<th>Side</th>" in body, "the trades list has no Side column")

    def _table_labels(self, body):
        final_table = _table(body, "final")
        self.assertTrue("<th>Pairs</th>" in final_table, "the final table has no Pairs")
        self.assertTrue(
            "<th>Profit after costs</th>" in final_table,
            "the final table has no Profit after costs",
        )
        self.assertTrue(
            "<th>Profit, costs doubled</th>" in final_table,
            "the final table has no Profit, costs doubled",
        )
        self.assertTrue(
            "<th>Trades</th>" not in final_table, "the final table says Trades"
        )
        self.assertTrue(
            "<th>More than holding</th>" not in final_table,
            "the final table says More than holding",
        )
        tries_table = _table(body, "tries")
        self.assertTrue("<th>Pairs</th>" in tries_table, "the tries table has no Pairs")
        self.assertTrue(
            "<th>Profit after costs</th>" in tries_table,
            "the tries table has no Profit after costs",
        )
        self.assertTrue(
            "<th>Trades</th>" not in tries_table, "the tries table says Trades"
        )

    def _dip_page(self, dip_body):
        dip_parts = test_page._parts(dip_body)
        self.assertIn("final", dip_parts)
        self.assertIn("above_holding", dip_parts["final"])
        self.assertIn("holding", dip_parts["final"])
        dip_summary, dip_seen = test_summary._summary(dip_body)
        self.assertTrue(dip_seen, "the dip page has no summary")
        dip_labels = [card["label"] for card in dip_summary.cards]
        self.assertTrue("Trades" in dip_labels, "the dip summary has no Trades")
        self.assertTrue(
            "More than holding" in dip_labels,
            "the dip summary has no More than holding",
        )
        for part in test_trades._parts_of(dip_body).parts:
            for row in part["rows"]:
                self.assertTrue("side" not in row, "a dip trade has a side")
        self.assertTrue(
            "<th>Side</th>" not in dip_body, "the dip page has a Side column"
        )

    def test_the_page_before_a_verdict(self):
        from app import words

        self._pairs_approved("pairs-one")
        line = self._ideas().try_older("home", "pairs-one", self._prices(), TODAY)
        port = self._served()
        body = self._page(port, "pairs-one")
        summary, seen = test_summary._summary(body)
        self.assertTrue(seen, "the page has no summary")
        cards = summary.cards
        self.assertTrue(
            [card["field"] for card in cards]
            == ["try_number", "trades", "profit", "outcome"],
            "the summary's cards before a verdict are not the try's",
        )
        self.assertTrue(
            [card["label"] for card in cards]
            == ["Try", "Pairs", "Profit after costs", "Outcome"],
            "the summary's labels before a verdict are not the pairs labels",
        )
        self.assertTrue(
            cards[2]["value"] == words.money(line["profit"]),
            "the summary's profit before a verdict is not money",
        )
