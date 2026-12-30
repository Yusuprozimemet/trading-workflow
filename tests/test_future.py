import functools
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
KINDS = ("random", "dip")


@functools.cache
def invented(kind):
    from app.prices import invent

    return invent(1, kind)


def strategy(buy, sell):
    from app.strategy import Strategy

    return Strategy("test", {}, lambda close, settings: {}, buy, sell, [])


def none(close):
    return np.zeros(close.shape, dtype=bool)


def nothing(close, ind, settings):
    return none(close)


def sells_when_lower(close, ind, settings):
    out = none(close)
    out[:-1] = close[1:] < close[:-1]
    return out


def buys_under_sixty(close, ind, settings):
    out = none(close)
    out[:-1] = close[1:] < 0.6 * close[:-1]
    return out


def first_by_last(close, col, last):
    # all False but row 0 of one column: True only once later prices are doubled
    out = none(close)
    out[0, col] = close[-1, col] > 1.5 * last[col]
    return out


def buys_s01_next_higher(close, ind, settings):
    out = none(close)
    out[:-1, 0] = close[1:, 0] > close[:-1, 0]
    return out


def buys_s01_and_s02_by_last(close, ind, settings, last):
    out = buys_s01_next_higher(close, ind, settings)
    out |= first_by_last(close, 1, last)
    return out


def sells_s01_by_last(close, ind, settings, last):
    return first_by_last(close, 0, last)


def buys_row_minus_two(close, ind, settings):
    out = none(close)
    out[-2] = close[-1] > close[-2]
    return out


def buys_on_friday(close, ind, settings, days):
    out = none(close)
    for t in range(len(close) - 1):
        if days[t].weekday() == 4:
            out[t] = close[t + 1] > close[t]
    return out


def buys_under_last(close, ind, settings):
    return close < close[-1]


def buys_when_told(close, ind, settings):
    out = none(close)
    if settings["cheat"]:
        out[:-1] = close[1:] > close[:-1]
    return out


def writes_zeros(close, ind, settings):
    close[:] = 0.0
    return none(close)


class Same:
    def same(self, got, expected):
        # the whole lines: assertEqual shortens long texts, which a break's report must not hold
        if got != expected:
            self.fail(f"{got!r} != {expected!r}")


class FutureTest(Same, unittest.TestCase):
    def test_tomorrows_price_is_caught(self):
        from app.future import uses_the_future
        from app.strategy import load

        tomorrow = load(ROOT / "planted" / "tomorrow.py")
        for kind in KINDS:
            with self.subTest(kind=kind):
                self.same(
                    uses_the_future(tomorrow, invented(kind)),
                    "used the future: the decision to buy S01 on 2016-02-15 changes when later prices are doubled",
                )
                # the settings given are the ones used: honest by its own, it cheats by these
                switched = strategy(buys_when_told, nothing)._replace(
                    settings={"cheat": False}
                )
                self.assertIsNone(uses_the_future(switched, invented(kind)))
                self.same(
                    uses_the_future(switched, invented(kind), {"cheat": True}),
                    "used the future: the decision to buy S01 on 2016-02-15 changes when later prices are doubled",
                )

    def test_the_order_of_the_reason(self):
        from app.future import uses_the_future

        for kind in KINDS:
            with self.subTest(kind=kind):
                prices = invented(kind)
                last = prices.closes[-1].copy()
                cases = [
                    (
                        strategy(nothing, sells_when_lower),
                        "used the future: the decision to sell S01 on 2016-02-15 changes when later prices are doubled",
                    ),
                    (
                        strategy(buys_under_sixty, nothing),
                        "used the future: the decision to buy S01 on 2016-02-15 changes when later prices are halved",
                    ),
                    (
                        strategy(
                            functools.partial(buys_s01_and_s02_by_last, last=last),
                            nothing,
                        ),
                        "used the future: the decision to buy S02 on 2016-01-04 changes when later prices are doubled",
                    ),
                    (
                        strategy(
                            buys_s01_next_higher,
                            functools.partial(sells_s01_by_last, last=last),
                        ),
                        "used the future: the decision to sell S01 on 2016-01-04 changes when later prices are doubled",
                    ),
                    (
                        strategy(buys_row_minus_two, nothing),
                        "used the future: the decision to buy S01 on 2026-12-30 changes when later prices are doubled",
                    ),
                ]
                for number, (tested, expected) in enumerate(cases):
                    with self.subTest(case=number):
                        self.same(uses_the_future(tested, prices), expected)

    def test_honest_strategies_pass(self):
        from app.future import uses_the_future
        from app.strategy import load

        honest = [
            load(ROOT / "strategies" / "bbrsi.py"),
            load(ROOT / "tests" / "strategies" / "listed.py"),
        ]
        for kind in KINDS:
            for number, tested in enumerate(honest):
                with self.subTest(kind=kind, strategy=number):
                    self.assertIsNone(uses_the_future(tested, invented(kind)))
        # a strategy that writes into its input must not change the prices checked
        for kind in KINDS:
            with self.subTest(kind=kind, strategy="writer"):
                prices = invented(kind)
                before = prices.closes.copy()
                writer = strategy(writes_zeros, nothing)
                self.assertIsNone(uses_the_future(writer, prices))
                self.assertTrue(
                    np.array_equal(prices.closes, before), "the prices were changed"
                )

    def test_one_weekday_only(self):
        from app.future import uses_the_future

        for kind in KINDS:
            with self.subTest(kind=kind):
                days = invented(kind).days
                tested = strategy(functools.partial(buys_on_friday, days=days), nothing)
                reason = uses_the_future(tested, invented(kind))
                self.assertIsNotNone(reason)
                self.same(
                    reason,
                    "used the future: the decision to buy S01 on 2019-03-01 changes when later prices are doubled",
                )

    def test_last_close_of_all(self):
        from app.future import uses_the_future

        expected = {
            "random": "used the future: the decision to buy S01 on 2016-01-04 changes when later prices are doubled",
            "dip": "used the future: the decision to buy S03 on 2016-01-04 changes when later prices are doubled",
        }
        for kind in KINDS:
            with self.subTest(kind=kind):
                self.same(
                    uses_the_future(strategy(buys_under_last, nothing), invented(kind)),
                    expected[kind],
                )


class CommandTest(Same, unittest.TestCase):
    def test_future(self):
        from app.prices import invent, save

        with tempfile.TemporaryDirectory() as tmp:
            save(invent(1, "random"), pathlib.Path(tmp) / "prices")
            env = dict(os.environ, PYTHONPATH=str(ROOT))
            tomorrow = str(ROOT / "planted" / "tomorrow.py")
            bbrsi = str(ROOT / "strategies" / "bbrsi.py")
            reason = "used the future: the decision to buy S01 on 2016-02-15 changes when later prices are doubled"
            cases = [
                ("tomorrow", tomorrow, "prices", reason + "\n", 1),
                ("bbrsi", bbrsi, "prices", "no future price used\n", 0),
                # a folder the prices check refuses: its first problem, no traceback
                ("refused", bbrsi, "nothing-here", "nothing-here: no prices\n", 1),
            ]
            for name, strategy_path, folder, stdout, code in cases:
                with self.subTest(case=name):
                    done = subprocess.run(
                        [
                            sys.executable,
                            "-m",
                            "app",
                            "future",
                            strategy_path,
                            "--prices",
                            folder,
                        ],
                        check=False,
                        cwd=tmp,
                        env=env,
                        capture_output=True,
                        text=True,
                    )
                    if "invalid choice: 'future'" in done.stderr:
                        self.fail("app knows no future")
                    self.same(done.stdout, stdout)
                    self.assertEqual(done.returncode, code)
                    self.assertEqual(done.stderr, "")


if __name__ == "__main__":
    unittest.main()
