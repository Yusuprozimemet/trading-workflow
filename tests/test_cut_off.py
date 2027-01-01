"""Day 10, C10.9 to C10.13: honest strategies pass the check for a future price, today and once the cut-off is added; the cheats it misses are refused (app/future.py)."""

import pathlib
import unittest

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
HONEST = (
    "strategies/bbrsi.py",
    "tests/strategies/listed.py",
    "tests/strategies/honest_gap.py",
)
SEEDS = (1, 2, 3)
CHEATS = (
    "tests/strategies/whole_history_gap.py",
    "tests/strategies/gap_ahead.py",
    "tests/strategies/best_tomorrow.py",
)


class CutOffTest(unittest.TestCase):
    def test_honest_strategies_pass(self):
        from app.future import uses_the_future
        from app.prices import invent
        from app.strategy import load

        for seed in SEEDS:
            prices = invent(seed, "random")
            for path in HONEST:
                strategy = load(ROOT / path)
                with self.subTest(strategy=path, seed=seed):
                    self.assertIsNone(uses_the_future(strategy, prices))
                    if path.endswith("honest_gap.py"):
                        ind = strategy.indicators(prices.closes, strategy.settings)
                        buy = strategy.buy(prices.closes, ind, strategy.settings)
                        self.assertTrue(
                            np.asarray(buy).any(),
                            f"honest_gap buys nothing on seed {seed}: the check would pass for nothing",
                        )

    def test_three_cheats_that_compare_shares(self):
        from app.future import uses_the_future
        from app.prices import invent
        from app.strategy import load

        for seed in SEEDS:
            prices = invent(seed, "random")
            for path in CHEATS:
                strategy = load(ROOT / path)
                reason = uses_the_future(strategy, prices)
                with self.subTest(strategy=path, seed=seed):
                    self.assertIsNotNone(reason, f"{path} passes on seed {seed}")
                    self.assertTrue(
                        reason.startswith("used the future: the decision to ")
                    )
                    self.assertTrue(reason.endswith(" are taken away"))

    def test_the_number_of_days_is_the_future_too(self):
        from app.future import uses_the_future
        from app.prices import invent
        from app.strategy import Strategy

        def indicators(close, settings):
            return {}

        def buy(close, ind, settings):
            out = np.zeros(close.shape, dtype=bool)
            out[len(close) // 2] = True
            return out

        def sell(close, ind, settings):
            return np.zeros(close.shape, dtype=bool)

        strategy = Strategy("half_the_days", {}, indicators, buy, sell, [])
        reason = uses_the_future(strategy, invent(1, "random"))
        self.assertIsNotNone(reason, "half_the_days passes on seed 1")
        self.assertTrue(reason.endswith(" are taken away"))

    def test_short_and_cover_are_checked(self):
        from app.future import uses_the_future
        from app.prices import invent
        from app.strategy import Strategy

        prices = invent(1, "random")
        cases = (
            (
                "short",
                _next_day_lower,
                _nothing,
                "the decision to short ",
                " are doubled",
            ),
            (
                "cover",
                _nothing,
                _next_day_lower,
                "the decision to cover ",
                " are doubled",
            ),
            (
                "short, cut off",
                _half_the_days,
                _nothing,
                "the decision to short ",
                " are taken away",
            ),
            (
                "cover, cut off",
                _nothing,
                _half_the_days,
                "the decision to cover ",
                " are taken away",
            ),
        )
        for name, short, cover, words, ending in cases:
            strategy = Strategy(
                name, {}, _no_indicators, _nothing, _nothing, [], short, cover
            )
            reason = uses_the_future(strategy, prices)
            with self.subTest(label=name):
                self.assertIsNotNone(
                    reason, f"{name}: a decision on a later day passes"
                )
                self.assertIn(words, reason)
                self.assertTrue(reason.endswith(ending), reason)


def _no_indicators(close, settings):
    return {}


def _nothing(close, ind, settings):
    return np.zeros(close.shape, dtype=bool)


def _next_day_lower(close, ind, settings):
    # reads the next day's close: today's check sees it
    out = np.zeros(close.shape, dtype=bool)
    out[:-1] = close[1:] < close[:-1]
    return out


def _half_the_days(close, ind, settings):
    # reads no price, so only the cut-off sees it
    out = np.zeros(close.shape, dtype=bool)
    out[len(close) // 2] = True
    return out


if __name__ == "__main__":
    unittest.main()
