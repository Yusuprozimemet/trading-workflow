import functools
import importlib.util
import pathlib
import random
import unittest

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "pass_mark_trend", ROOT / "checks" / "pass_mark_trend.py"
)
reference = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference)


@functools.cache
def invent_trend(seed):
    # fails on main: "No module named 'app.trend_prices'"
    from app.trend_prices import invent_trend as app_invent_trend

    return app_invent_trend(seed)


@functools.cache
def reference_prices(seed):
    return reference.prices(seed, "trend")


@functools.cache
def random_prices(seed):
    from app.prices import invent as app_invent

    return app_invent(seed, "random")


def rising(seed, n):
    """Whether each share is in a rising stretch on each day, worked out from the seed alone."""
    blocks = 2 * 20 + 1
    raw = (
        random.Random(seed)
        .getrandbits(32 * n * blocks * 4)
        .to_bytes(4 * n * blocks * 4, "little")
    )
    u = np.frombuffer(raw, dtype="<u4").reshape(n, blocks, 4) / 2.0**32
    place = np.floor(u[0, 21:, 1] * 80)
    return ((np.arange(n)[:, None] + place) // 40) % 2 == 0


def mean(changes):
    """The average change, to four decimals: a break's report stays the same on any machine."""
    return round(float(changes.mean()), 4)


class TrendPricesTest(unittest.TestCase):
    def test_same_as_the_reference(self):
        from app.prices import SHARES

        for seed in range(1, 6):
            with self.subTest(seed=seed):
                got = invent_trend(seed)
                want = reference_prices(seed)
                rand = random_prices(seed)
                self.assertEqual(got.closes.shape, (2869, 20))
                self.assertTrue(np.array_equal(got.closes, want.closes))
                self.assertEqual(got.days, rand.days)
                self.assertEqual(got.shares, rand.shares)
                self.assertEqual(got.shares, list(SHARES))
                self.assertEqual(got.seed, seed)
                self.assertEqual(got.kind, "trend")
                # a share with no planted fall is still a key, as in every Prices
                self.assertTrue(got.falls == want.falls)

    def test_seed_1(self):
        got = invent_trend(1)
        self.assertEqual(float(got.closes[0, got.shares.index("S01")]), 98.53)
        self.assertGreaterEqual(float(got.closes.min()), 14.03)

    def test_the_direction_turns(self):
        seed = 1
        n = len(random_prices(seed).days)
        up = rising(seed, n)
        trend = invent_trend(seed).closes
        rand = random_prices(seed).closes
        change = {
            "trend": trend[1:] / trend[:-1] - 1,
            "random": rand[1:] / rand[:-1] - 1,
        }
        for i, share in enumerate(random_prices(seed).shares):
            with self.subTest(share=share):
                rising_days = up[1:, i]
                falling_days = ~up[1:, i]
                self.assertGreater(mean(change["trend"][rising_days, i]), 0.002)
                self.assertLess(mean(change["trend"][falling_days, i]), -0.002)
                self.assertGreater(mean(change["random"][rising_days, i]), -0.002)
                self.assertLess(mean(change["random"][rising_days, i]), 0.002)
                self.assertGreater(mean(change["random"][falling_days, i]), -0.002)
                self.assertLess(mean(change["random"][falling_days, i]), 0.002)
