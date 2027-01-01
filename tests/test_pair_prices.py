import functools
import importlib.util
import pathlib
import unittest

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "pairs_prices", ROOT / "checks" / "pairs_prices.py"
)
reference = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference)


@functools.cache
def invent_pairs(seed, kind):
    # fails on main: "No module named 'app.pair_prices'"
    from app.pair_prices import invent_pairs as app_invent_pairs

    return app_invent_pairs(seed, kind)


@functools.cache
def reference_prices(seed, kind):
    return reference.prices(seed, kind)


@functools.cache
def random_prices(seed):
    from app.prices import invent as app_invent

    return app_invent(seed, "random")


class PairPricesTest(unittest.TestCase):
    def test_same_as_the_reference(self):
        from app.prices import SHARES

        for seed in range(1, 6):
            for kind in ("random", "good"):
                with self.subTest(seed=seed, kind=kind):
                    got = invent_pairs(seed, kind)
                    want = reference_prices(seed, kind)
                    random = random_prices(seed)
                    self.assertEqual(got.closes.shape, (2869, 20))
                    self.assertTrue(np.array_equal(got.closes, want.closes))
                    self.assertEqual(got.days, random.days)
                    self.assertEqual(got.shares, random.shares)
                    self.assertEqual(got.shares, list(SHARES))
                    self.assertEqual(got.kind, kind)
                    self.assertEqual(got.seed, seed)
                    self.assertTrue(
                        np.array_equal(got.closes[:, 1::2], random.closes[:, 1::2])
                    )

    def test_other_kinds(self):
        from app.pair_prices import invent_pairs as app_invent_pairs

        with self.assertRaises(ValueError) as cm:
            app_invent_pairs(1, "dip")
        self.assertEqual(str(cm.exception), "kind must be random or good, not 'dip'")

    def test_the_gap_comes_back_or_does_not(self):
        for seed in range(1, 6):
            for kind in ("good", "random"):
                with self.subTest(seed=seed, kind=kind):
                    days = reference.half_life(invent_pairs(seed, kind).closes)
                    if kind == "good":
                        self.assertIsNotNone(days)
                        self.assertTrue(18 <= days <= 24)
                    else:
                        self.assertTrue(days is None or days > 1000)


if __name__ == "__main__":
    unittest.main()
