import datetime
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
EIGHT_DAYS = [datetime.date(2024, 1, day) for day in (2, 3, 4, 5, 8, 9, 10, 11)]
# one row per day: AAA's close, then BBB's
EIGHT_CLOSES = [
    [20.00, 50.00],
    [21.37, 49.00],
    [22.10, 48.00],
    [23.45, 47.11],
    [23.00, 46.00],
    [24.00, 47.50],
    [19.99, 48.25],
    [20.50, 51.30],
]
LISTED_FILE = "tests/strategies/listed.py"
WHOLE = """import numpy as np

SETTINGS = {{}}


def indicators(close, settings):
    return {{}}


def buy(close, ind, settings):
    return {buy}


def sell(close, ind, settings):
    return np.zeros(close.shape, dtype=bool)
"""


class TesterHelpers:
    def same(self, got, expected):
        self.assertTrue(got == expected, f"{got!r} != {expected!r}")

    def runner(self):
        if not (ROOT / "app" / "tester.py").exists():
            self.fail("there is no app/tester.py")
        from app.tester import run

        return run

    def listed(self):
        from app.strategy import load

        return load(LISTED_FILE)

    def prices(self, days, closes, shares):
        from app.prices import Prices

        return Prices(
            seed=None,
            kind="folder",
            days=list(days),
            shares=list(shares),
            closes=np.array(closes, dtype=np.float64),
            falls={share: [] for share in shares},
        )

    def eight(self):
        return self.prices(EIGHT_DAYS, EIGHT_CLOSES, ("AAA", "BBB"))

    def check_trade(self, trade, fields):
        for name, expected in fields.items():
            self.assertIn(name, trade._fields, f"a trade has no field {name}")
            got = getattr(trade, name)
            self.assertTrue(
                got == expected, f"{trade.share} {name}: {got!r} != {expected!r}"
            )


class HandTradesTest(TesterHelpers, unittest.TestCase):
    def test_three_trades_to_the_cent(self):
        run = self.runner()
        result = run(self.listed(), self.eight())
        self.same(len(result.trades), 3)
        self.check_trade(
            result.trades[0],
            {
                "share": "AAA",
                "decided": datetime.date(2024, 1, 2),
                "bought": datetime.date(2024, 1, 3),
                "bought_at": Decimal("21.37"),
                "sold": datetime.date(2024, 1, 5),
                "sold_at": Decimal("23.45"),
                "proceeds": Decimal("1097.33"),
                "cost_bought": Decimal("1.00"),
                "cost_sold": Decimal("1.10"),
                "profit": Decimal("95.23"),
                "at_end": False,
            },
        )
        self.check_trade(
            result.trades[1],
            {
                "share": "AAA",
                "decided": datetime.date(2024, 1, 8),
                "bought": datetime.date(2024, 1, 9),
                "bought_at": Decimal("24.00"),
                "sold": datetime.date(2024, 1, 10),
                "sold_at": Decimal("19.99"),
                "proceeds": Decimal("832.92"),
                "cost_bought": Decimal("1.00"),
                "cost_sold": Decimal("0.83"),
                "profit": Decimal("-168.91"),
                "at_end": False,
            },
        )
        self.check_trade(
            result.trades[2],
            {
                "share": "BBB",
                "decided": datetime.date(2024, 1, 5),
                "bought": datetime.date(2024, 1, 8),
                "bought_at": Decimal("46.00"),
                "sold": datetime.date(2024, 1, 11),
                "sold_at": Decimal("51.30"),
                "proceeds": Decimal("1115.22"),
                "cost_bought": Decimal("1.00"),
                "cost_sold": Decimal("1.12"),
                "profit": Decimal("113.10"),
                "at_end": True,
            },
        )

    def test_rounding(self):
        run = self.runner()
        settings = {"buy": [[1, 1]], "sell": [[2, 1]]}
        days = EIGHT_DAYS[:3]
        cheap = self.prices(days, [[20.00], [20.00], [20.10]], ("AAA",))
        result = run(self.listed(), cheap, settings=settings)
        self.same(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {
                "cost_bought": Decimal("1.00"),
                "cost_sold": Decimal("1.01"),
                "profit": Decimal("2.99"),
            },
        )
        dear = self.prices(days, [[7.00], [7.00], [7000.00]], ("AAA",))
        result = run(self.listed(), dear, settings=settings)
        self.same(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {
                "proceeds": Decimal("1000000.00"),
                "cost_bought": Decimal("1.00"),
                "cost_sold": Decimal("1000.00"),
                "profit": Decimal("997999.00"),
            },
        )

    def test_values_day_by_day(self):
        run = self.runner()
        result = run(self.listed(), self.eight())
        self.same(len(result.days), 8)
        values = [
            Decimal(text)
            for text in (
                "2000.00",
                "1999.00",
                "2033.16",
                "2095.23",
                "2094.23",
                "2125.84",
                "1974.23",
                "2039.42",
            )
        ]
        self.same([day.value for day in result.days], values)
        in_market = [
            Decimal(text)
            for text in (
                "0",
                "1000",
                "1000",
                "0",
                "1000",
                "2000",
                "1000",
                "0",
            )
        ]
        self.same([day.in_market for day in result.days], in_market)
        self.same([day.day for day in result.days], EIGHT_DAYS)
        self.same(result.profit, Decimal("39.42"))
        self.same(result.costs, Decimal("6.05"))
        self.same(result.profit_costs_doubled, Decimal("33.37"))

    def test_decisions_that_do_nothing(self):
        run = self.runner()
        listed = self.listed()
        eight = self.eight()
        nothing = (
            {"buy": [[8, 1]], "sell": []},
            {"buy": [], "sell": [[1, 1], [3, 2]]},
            {"buy": [[7, 1]], "sell": []},
        )
        for settings in nothing:
            got = len(run(listed, eight, settings=settings).trades)
            self.assertTrue(got == 0, f"{settings}: {got!r} trades, not 0")
        result = run(
            listed, eight, settings={"buy": [[1, 1], [2, 1]], "sell": [[2, 1]]}
        )
        self.same(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {
                "share": "AAA",
                "decided": datetime.date(2024, 1, 2),
                "bought": datetime.date(2024, 1, 3),
                "bought_at": Decimal("21.37"),
                "sold": datetime.date(2024, 1, 4),
                "sold_at": Decimal("22.10"),
                "proceeds": Decimal("1034.16"),
                "cost_bought": Decimal("1.00"),
                "cost_sold": Decimal("1.03"),
                "profit": Decimal("32.13"),
                "at_end": False,
            },
        )

    def test_both_on_one_day(self):
        run = self.runner()
        result = run(
            self.listed(), self.eight(), settings={"buy": [[1, 1]], "sell": [[1, 1]]}
        )
        self.same(len(result.trades), 1)
        self.check_trade(
            result.trades[0],
            {
                "share": "AAA",
                "decided": datetime.date(2024, 1, 2),
                "bought": datetime.date(2024, 1, 3),
                "bought_at": Decimal("21.37"),
                "sold": datetime.date(2024, 1, 11),
                "sold_at": Decimal("20.50"),
                "at_end": True,
            },
        )

    def test_first_day(self):
        run = self.runner()
        result = run(self.listed(), self.eight(), first=datetime.date(2024, 1, 5))
        self.same(len(result.trades), 2)
        bought = sorted(
            (trade.share, trade.bought, trade.bought_at) for trade in result.trades
        )
        expected = [
            ("AAA", datetime.date(2024, 1, 9), Decimal("24.00")),
            ("BBB", datetime.date(2024, 1, 8), Decimal("46.00")),
        ]
        self.same(bought, expected)
        self.same(result.profit, Decimal("-55.81"))
        self.same(len(result.days), 5)
        self.same(result.days[0].day, datetime.date(2024, 1, 5))
        self.same(result.days[0].value, Decimal("2000.00"))

        # from day 2: day 1's buy of AAA is before the test and is not traded
        result = run(self.listed(), self.eight(), first=datetime.date(2024, 1, 3))
        self.same(
            sorted((t.share, t.bought, t.bought_at) for t in result.trades), expected
        )
        self.same(len(result.days), 7)

        # a first day after the last: no days, no trades, no profit
        result = run(self.listed(), self.eight(), first=datetime.date(2024, 2, 1))
        self.same((result.days, result.trades), ([], []))
        self.same(result.profit, Decimal(0))


class TesterRefusesTest(TesterHelpers, unittest.TestCase):
    def refused(self, buy):
        run = self.runner()
        from app.strategy import load

        prices = self.eight()
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "strategy.py"
            path.write_bytes(WHOLE.format(buy=buy).encode("utf8"))
            strategy = load(str(path))
            try:
                run(strategy, prices)
            except ValueError as err:
                return str(err).replace(str(path), "<file>")
            except Exception as err:  # noqa: BLE001 (the tester only refuses with a ValueError)
                self.fail(f"{type(err).__name__} instead of a refusal")
        self.fail("the file was not refused")

    def test_wrong_shape(self):
        got = self.refused("np.zeros((close.shape[0] - 1, close.shape[1]), dtype=bool)")
        self.same(got, "<file>: buy gave 7 days for 8")

    def test_not_yes_or_no(self):
        got = self.refused("np.zeros(close.shape)")
        self.same(got, "<file>: buy gave numbers, not yes or no")


class RecordOfATestTest(TesterHelpers, unittest.TestCase):
    def money(self, field, text):
        ok = isinstance(text, str) and re.fullmatch(r"-?\d+\.\d\d", text) is not None
        self.assertTrue(ok, f"{field}: {text!r} is not money")

    def test_round_trip(self):
        result = self.runner()(self.listed(), self.eight())
        if not hasattr(result, "to_dict"):
            self.fail("a result has no to_dict")
        record = result.to_dict()
        keys = ["name", "settings", "amount", "cost_rate", "trades", "days"]
        keys += ["profit", "costs", "profit_costs_doubled"]
        self.same(sorted(record), sorted(keys))
        self.same(record["name"], LISTED_FILE)
        self.same(
            record["settings"],
            {"buy": [[1, 1], [5, 1], [4, 2]], "sell": [[3, 1], [6, 1]]},
        )
        self.same(record["amount"], "1000.00")
        self.same(record["cost_rate"], "0.001")
        self.same(record["profit"], "39.42")
        self.same(record["costs"], "6.05")
        self.same(record["profit_costs_doubled"], "33.37")
        for field in ["amount", "profit", "costs", "profit_costs_doubled"]:
            self.money(field, record[field])
        self.check_days(record["days"])
        self.check_trades(record["trades"], result.trades)
        self.assertEqual(json.loads(json.dumps(record)), record)

        # settings given as tuples are recorded as the lists JSON reads back
        tuples = {"buy": ((1, 1),), "sell": ((3, 1),)}
        record = self.runner()(self.listed(), self.eight(), settings=tuples).to_dict()
        self.same(record["settings"], {"buy": [[1, 1]], "sell": [[3, 1]]})
        self.assertEqual(json.loads(json.dumps(record)), record)

    def check_days(self, days):
        self.assertEqual(len(days), 8)
        self.same([d["day"] for d in days], [d.isoformat() for d in EIGHT_DAYS])
        values = ["2000.00", "1999.00", "2033.16", "2095.23"]
        values += ["2094.23", "2125.84", "1974.23", "2039.42"]
        self.same([d["value"] for d in days], values)
        in_market = ["0.00", "1000.00", "1000.00", "0.00"]
        in_market += ["1000.00", "2000.00", "1000.00", "0.00"]
        self.same([d["in_market"] for d in days], in_market)
        for day in days:
            self.assertEqual(sorted(day), ["day", "in_market", "value"])
            self.money("value", day["value"])
            self.money("in_market", day["in_market"])

    def check_trades(self, trades, results):
        from app.tester import Trade

        self.assertEqual(len(trades), 3)
        money = ["bought_at", "amount", "sold_at", "proceeds"]
        money += ["cost_bought", "cost_sold", "profit"]
        for trade, got in zip(trades, results):
            self.assertEqual(sorted(trade), sorted(Trade._fields))
            for field in money:
                self.money(field, trade[field])
            self.same(Decimal(trade["shares"]), got.shares)
        first = {
            "share": "AAA",
            "decided": "2024-01-02",
            "bought": "2024-01-03",
            "bought_at": "21.37",
            "amount": "1000.00",
            "sold": "2024-01-05",
            "sold_at": "23.45",
            "proceeds": "1097.33",
            "cost_bought": "1.00",
            "cost_sold": "1.10",
            "profit": "95.23",
            "at_end": False,
        }
        for field, expected in first.items():
            self.same(trades[0][field], expected)
        self.same(trades[-1]["share"], "BBB")
        self.same(trades[-1]["proceeds"], "1115.22")
        self.same(trades[-1]["at_end"], True)


PEEK = """import numpy as np

SETTINGS = {}


def indicators(close, settings):
    return {}


def buy(close, ind, settings):
    close = np.asarray(close)
    if close.shape[0] <= 2304:
        return np.full(close.shape, False, dtype=bool)
    later = np.concatenate([close[1:], close[-1:]])
    return later > close * 1.02


def sell(close, ind, settings):
    close = np.asarray(close)
    return np.full(close.shape, close.shape[0] > 2304, dtype=bool)
"""


class CommandTest(unittest.TestCase):
    def run_test_command(self, cwd, *args, command="test"):
        env = dict(os.environ, PYTHONPATH=str(ROOT))
        done = subprocess.run(
            [sys.executable, "-m", "app", command, *args],
            check=False,
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
        )
        if f"invalid choice: '{command}'" in done.stderr:
            self.fail(f"app knows no {command}")
        return done

    def eight_folder(self, folder, skip=None):
        folder.mkdir()
        for column, share in enumerate(["AAA", "BBB"]):
            lines = ["day,close\n"]
            for day, closes in zip(EIGHT_DAYS, EIGHT_CLOSES):
                if share == "AAA" and day == skip:
                    continue
                lines.append(f"{day.isoformat()},{closes[column]:.2f}\n")
            (folder / f"{share}.csv").write_bytes("".join(lines).encode("utf8"))

    def test_test_prints_and_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            self.eight_folder(root / "eight")
            done = self.run_test_command(
                ROOT,
                LISTED_FILE,
                "--prices",
                str(root / "eight"),
                "--out",
                str(root / "record.json"),
            )
            self.assertTrue(
                done.stdout
                == "3 trades, profit 39.42 after costs of 6.05\nthe newer prices stay closed: they open for a locked idea, once\n",
                "test printed another output",
            )
            self.assertEqual(done.returncode, 0)
            written = root / "record.json"
            self.assertTrue(written.exists(), "no record.json was written")
            record = json.loads(written.read_bytes())
            self.assertIn("name", record)
            self.assertIn("profit", record)
            self.assertIn("trades", record)
            self.assertIn("days", record)
            self.assertEqual(record["name"], LISTED_FILE)
            self.assertEqual(record["profit"], "39.42")
            self.assertEqual(len(record["trades"]), 3)
            self.assertEqual(len(record["days"]), 8)
            shares = [trade["share"] for trade in record["trades"]]
            self.assertEqual(shares, ["AAA", "AAA", "BBB"])

            strategy = str(ROOT / LISTED_FILE)
            done = self.run_test_command(root, strategy, "--prices", "eight")
            self.assertTrue(
                done.stdout
                == "3 trades, profit 39.42 after costs of 6.05\nthe newer prices stay closed: they open for a locked idea, once\n",
                "test printed another output",
            )
            self.assertEqual(done.returncode, 0)
            self.assertEqual(sorted(os.listdir(root)), ["eight", "record.json"])

    def test_test_refused_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            self.eight_folder(root / "eight")
            (root / "bad.py").write_bytes(b"import os\n")
            done = self.run_test_command(
                root, "bad.py", "--prices", "eight", "--out", "result.json"
            )
            self.assertEqual(
                done.stdout,
                "bad.py imports os: a strategy file may import numpy and math only\n",
            )
            self.assertEqual(done.returncode, 1)
            self.assertFalse("Traceback" in done.stderr, "a traceback came with it")
            self.assertFalse((root / "result.json").exists(), "result.json was written")

    def test_test_refused_prices(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            self.eight_folder(root / "gap", skip=datetime.date(2024, 1, 4))
            strategy = str(ROOT / LISTED_FILE)
            done = self.run_test_command(
                root, strategy, "--prices", "gap", "--out", "result.json"
            )
            self.assertEqual(done.stdout, "AAA: 2024-01-04 is missing\n")
            self.assertEqual(done.returncode, 1)
            self.assertFalse("Traceback" in done.stderr, "a traceback came with it")
            self.assertFalse((root / "result.json").exists(), "result.json was written")

            done = self.run_test_command(
                root, strategy, "--prices", "nothing-here", "--out", "result.json"
            )
            self.assertEqual(done.stdout, "nothing-here: no prices\n")
            self.assertEqual(done.returncode, 1)
            self.assertFalse("Traceback" in done.stderr, "a traceback came with it")
            self.assertFalse((root / "result.json").exists(), "result.json was written")

    def test_newer_prices_stay_closed_outside_the_workflow(self):
        from app.prices import invent, save

        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            save(invent(5000, "dip"), root / "dip")
            self.assertTrue((root / "dip" / "invented.txt").exists(), "no invented.txt")
            shutil.copytree(root / "dip", root / "closed")
            (root / "closed" / "invented.txt").unlink()
            (root / "peek.py").write_bytes(PEEK.encode("utf8"))

            done = self.run_test_command(
                root, "peek.py", "--prices", "closed", "--out", "closed.json"
            )
            self.assertTrue(
                done.stdout
                == "0 trades, profit 0.00 after costs of 0.00\nthe newer prices stay closed: they open for a locked idea, once\n",
                "test did not keep the newer prices closed",
            )
            self.assertTrue(done.returncode == 0, "test did not exit 0")
            self.assertTrue(
                (root / "closed.json").exists(), "no closed.json was written"
            )
            days = json.loads((root / "closed.json").read_bytes())["days"]
            self.assertTrue(len(days) == 2304, "test was handed the newer prices")
            self.assertTrue(
                days[-1]["day"] == "2024-10-31", "test was handed the newer prices"
            )

            done = self.run_test_command(
                root, "peek.py", "--prices", "dip", "--out", "dip.json"
            )
            self.assertTrue(
                done.stdout == "4617 trades, profit -2806.36 after costs of 9240.41\n",
                "test did not use every day of an invented set",
            )
            self.assertTrue(done.returncode == 0, "test did not exit 0")
            days = json.loads((root / "dip.json").read_bytes())["days"]
            self.assertTrue(
                len(days) == 2869, "test did not use every day of an invented set"
            )

            done = self.run_test_command(
                root, "peek.py", "--prices", "closed", command="future"
            )
            self.assertTrue(
                done.stdout == "no future price used\n",
                "future was handed the newer prices",
            )
            self.assertTrue(done.returncode == 0, "future did not exit 0")
            done = self.run_test_command(
                root, "peek.py", "--prices", "dip", command="future"
            )
            self.assertTrue(
                done.stdout
                == "used the future: the decision to buy S01 on 2016-02-15 changes when later prices are doubled\n",
                "future did not use every day of an invented set",
            )
            self.assertTrue(done.returncode == 1, "future did not exit 1")
