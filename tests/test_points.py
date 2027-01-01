"""Day 14: the numbers of a drawing as data (C14.3–C14.5)."""

import json
import pathlib
import unittest
import xml.etree.ElementTree as ET

from tests.test_chart import EIGHT_CLOSES, _eight, _polylines
from tests.test_pairs_rule import AAA_CLOSES, prices_of
from tests.test_panel import CLOSES, hand_days
from tests.test_tester import TesterHelpers

ROOT = pathlib.Path(__file__).resolve().parent.parent
LISTED = ROOT / "tests" / "strategies" / "listed.py"
LISTED_SHORT = ROOT / "tests" / "strategies" / "listed_short.py"
BBRSI = ROOT / "strategies" / "bbrsi.py"
PAIRS = ROOT / "strategies" / "pairs.py"
POLYLINE = "{http://www.w3.org/2000/svg}polyline"
CIRCLE = "{http://www.w3.org/2000/svg}circle"
MARK_KEYS = ["time", "trade", "kind", "close", "position", "shape", "color"]


def _scenes():
    # the try and the final test of BBRSI on the same invented prices, as C14.4 draws them
    import app.ideas
    import app.prices
    import app.strategy
    import app.tester

    bbrsi = app.strategy.load(BBRSI)
    invented = app.prices.invent(5000, "dip")
    older = app.ideas._cut(invented, ["S01"], app.ideas.LAST_OLDER)
    newer = app.ideas._cut(invented, ["S01"], app.ideas.LAST_NEWER)
    try_run = app.tester.run(bbrsi, older, bbrsi.settings).to_dict()
    final = app.tester.run(
        bbrsi, newer, bbrsi.settings, first=app.ideas.FIRST_NEWER
    ).to_dict()
    return {"try": (bbrsi, older, try_run), "final": (bbrsi, newer, final)}


def _strokes(text):
    # the stroke of each polyline, by its class
    root = ET.fromstring(text)
    return {line.get("class"): line.get("stroke") for line in root.iter(POLYLINE)}


def _circles(text):
    # the day and close each circle of the drawing names, sorted
    root = ET.fromstring(text)
    found = [
        (c.get("data-day", ""), c.get("data-close", "")) for c in root.iter(CIRCLE)
    ]
    return sorted(found)


class PointsTest(TesterHelpers, unittest.TestCase):
    def test_the_eight_days(self):
        import app.points
        import app.strategy
        import app.tester

        listed = app.strategy.load(LISTED)
        eight = _eight()
        result = app.tester.run(listed, eight).to_dict()
        data = app.points.points(eight, listed, listed.settings, result, "AAA")
        self.assertEqual(
            sorted(data), ["lines", "marks", "panel"], "the data has other keys"
        )
        self.assertEqual(
            [line["name"] for line in data["lines"]],
            ["price"],
            "the lines are not price alone",
        )
        self._check_price(data["lines"][0])
        self.assertEqual(data["panel"], [], "the listed strategy has a panel")
        self._check_marks(data["marks"], result)

    def _check_price(self, price):
        self.assertEqual(price["precision"], 2, "the price is not at 2 places")
        self.assertEqual(price["color"], "white", "the price is not white")
        points = price["points"]
        self.assertEqual(len(points), 8, "the price does not have eight points")
        self.assertEqual(
            points[0],
            {"time": "2024-01-02", "value": 20.0},
            "the first price point is wrong",
        )
        self.assertEqual(
            points[-1],
            {"time": "2024-01-11", "value": 20.5},
            "the last price point is wrong",
        )
        values = [p["value"] for p in points]
        self.assertEqual(
            values,
            [row[0] for row in EIGHT_CLOSES],
            "the price values are not the closes",
        )

    def _check_marks(self, marks, result):
        self.assertEqual(len(marks), 4, "the share does not have four marks")
        self.assertEqual(
            [m["kind"] for m in marks],
            ["entry", "exit", "entry", "exit"],
            "the mark kinds are wrong",
        )
        self.assertEqual(
            [m["trade"] for m in marks],
            [1, 1, 2, 2],
            "the mark trade numbers are wrong",
        )
        for mark in marks:
            self.assertEqual(sorted(mark), sorted(MARK_KEYS), "a mark has other keys")
        for mark in marks[0::2]:
            self.assertEqual(mark["shape"], "arrowUp", "an entry is not arrowUp")
            self.assertEqual(mark["position"], "belowBar", "an entry is not belowBar")
            self.assertEqual(mark["color"], "#2bc4b0", "an entry is not #2bc4b0")
        for mark in marks[1::2]:
            self.assertEqual(mark["shape"], "arrowDown", "an exit is not arrowDown")
            self.assertEqual(mark["position"], "aboveBar", "an exit is not aboveBar")
            self.assertEqual(mark["color"], "orangered", "an exit is not orangered")
        self._check_against_record(marks, result)

    def _check_against_record(self, marks, result):
        trades = sorted(
            (t for t in result["trades"] if t["share"] == "AAA"),
            key=lambda t: t["bought"],
        )
        self.assertEqual(len(trades), 2, "the record does not hold two AAA trades")
        for number, trade in enumerate(trades):
            entry, exit_ = marks[2 * number], marks[2 * number + 1]
            self.assertEqual(
                entry["time"],
                trade["bought"],
                f"trade {number + 1}: the entry day is wrong",
            )
            self.assertEqual(
                entry["close"],
                trade["bought_at"],
                f"trade {number + 1}: the entry close is wrong",
            )
            self.assertEqual(
                exit_["time"],
                trade["sold"],
                f"trade {number + 1}: the exit day is wrong",
            )
            self.assertEqual(
                exit_["close"],
                trade["sold_at"],
                f"trade {number + 1}: the exit close is wrong",
            )

    def test_the_same_numbers_as_the_drawing(self):
        import app.chart
        import app.points

        for label, (strategy, prices, result) in _scenes().items():
            with self.subTest(scene=label):
                data = app.points.points(
                    prices, strategy, strategy.settings, result, "S01"
                )
                text = app.chart.svg(prices, strategy, strategy.settings, result, "S01")
                _, _, high, low = app.chart.drawn(
                    prices, strategy, strategy.settings, result, "S01"
                )
                self._check_scene(data, text, result, high, low)

    def _check_scene(self, data, text, result, high, low):
        self.assertEqual(
            [line["name"] for line in data["lines"]],
            ["price", "lower", "upper"],
            "the lines are not price, lower, upper",
        )
        strokes = _strokes(text)
        drawn = _polylines(text)
        for line in data["lines"]:
            self._check_line(line, strokes, drawn, result, high, low)
        self.assertEqual(
            sorted((m["time"], m["close"]) for m in data["marks"]),
            _circles(text),
            "the marks are not the drawing's circles",
        )

    def _check_line(self, line, strokes, drawn, result, high, low):
        name = line["name"]
        self.assertEqual(line["precision"], 2, f"{name}: the precision is not 2")
        self.assertIn(name, strokes, f"the drawing has no {name} line")
        self.assertEqual(
            line["color"],
            strokes[name],
            f"{name}: the colour is not the drawing's stroke",
        )
        days = [day["day"] for day in result["days"]]
        self.assertEqual(
            [p["time"] for p in line["points"]],
            days,
            f"{name}: the days are not the record's days",
        )
        self.assertIn(name, drawn, f"the drawing has no {name} points")
        self.assertEqual(
            len(drawn[name]), 1, f"the drawing has more than one {name} line"
        )
        valued = [(k, p) for k, p in enumerate(line["points"]) if "value" in p]
        self.assertEqual(
            len(valued),
            len(drawn[name][0]),
            f"{name}: the count of values is not the drawing's points",
        )
        for (k, point), (x, y) in zip(valued, drawn[name][0]):
            self.assertEqual(
                x, float(f"{k:.2f}"), f"{name}: a point is not at its day's place"
            )
            at = 200 if high == low else 400 * (high - point["value"]) / (high - low)
            self.assertLessEqual(
                abs(y - at), 0.01, f"{name}: a point is not at its value's height"
            )

    def test_a_day_with_no_value(self):
        import app.points

        strategy, prices, result = _scenes()["try"]
        data = app.points.points(prices, strategy, strategy.settings, result, "S01")
        days = [day["day"] for day in result["days"]]
        self.assertEqual(len(days), 2304, "the try does not have 2,304 days")
        lines = {line["name"]: line for line in data["lines"]}
        for name in ["lower", "upper"]:
            self.assertIn(name, lines, f"the lines have no {name}")
            self._check_gap(name, lines[name]["points"], days)
        try:
            json.dumps(data, allow_nan=False)
        except ValueError as error:
            self.fail(f"the data holds a number JSON cannot write: {error}")

    def _check_gap(self, name, points, days):
        self.assertEqual(len(points), len(days), f"{name}: a day is missing")
        for k, point in enumerate(points[:19]):
            self.assertEqual(
                point, {"time": days[k]}, f"{name}: day {k + 1} should have no value"
            )
        for point in points[19:]:
            self.assertIn("value", point, f"{name}: a later day has no value")
        with_value = sum("value" in p for p in points)
        self.assertEqual(
            with_value, 2285, f"{name}: the count of days with a value is wrong"
        )

    def test_the_panel_of_a_pair(self):
        import app.chart
        import app.points
        import app.strategy
        import app.tester

        pairs = app.strategy.load(PAIRS)
        hand = prices_of(["AAA", "BBB"], [[a, 100.00] for a in AAA_CLOSES])
        settings = {"days": 3, "wide": 1.0}
        result = app.tester.run(pairs, hand, settings).to_dict()
        data = app.points.points(hand, pairs, settings, result, "AAA")
        self.assertEqual(
            [line["name"] for line in data["panel"]],
            ["gap", "average", "upper", "lower"],
            "the panel names are wrong",
        )
        colours = app.chart.colours(pairs)
        for line in data["panel"]:
            self.assertEqual(
                line["precision"], 4, f"{line['name']}: the precision is not 4"
            )
            self.assertEqual(
                line["color"],
                colours[line["name"]],
                f"{line['name']}: the colour is not the chart's",
            )
        self.assertEqual(
            len({line["color"] for line in data["panel"]}),
            4,
            "two panel lines share a colour",
        )
        counts = [sum("value" in p for p in line["points"]) for line in data["panel"]]
        self.assertEqual(
            counts, [8, 6, 6, 6], "the values counted per panel line are wrong"
        )
        self.assertEqual(
            [line["name"] for line in data["lines"]],
            ["price"],
            "the pair's lines are not price alone",
        )

    def test_a_short_sale(self):
        import app.points
        import app.strategy
        import app.tester

        strategy = app.strategy.load(LISTED_SHORT)
        prices = self.prices(hand_days(), CLOSES, ("AAA", "BBB"))
        record = app.tester.run(strategy, prices).to_dict()
        self.assertEqual(len(record["trades"]), 1, "the short sale is not one trade")
        self.assertEqual(
            record["trades"][0].get("side"), "short", "the trade is not a short sale"
        )
        data = app.points.points(prices, strategy, strategy.settings, record, "AAA")
        entry = ["2024-01-03", 1, "entry", "50.00", "aboveBar", "arrowDown", "#2bc4b0"]
        exit_ = ["2024-01-08", 1, "exit", "50.00", "belowBar", "arrowUp", "orangered"]
        self.assertEqual(len(data["marks"]), 2, "the short sale has not two marks")
        for mark, want in zip(data["marks"], (entry, exit_)):
            for key, value in zip(MARK_KEYS, want):
                self.assertEqual(mark.get(key), value, f"{want[2]}: {key}")
