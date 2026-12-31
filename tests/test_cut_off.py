"""Day 10, C10.9: honest strategies pass the check for a future price, today and once the cut-off is added (app/future.py)."""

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


if __name__ == "__main__":
    unittest.main()
