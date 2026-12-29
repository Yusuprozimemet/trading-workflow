import datetime
import functools
import importlib.util
import pathlib
import unittest

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "pass_mark_dip", ROOT / "checks" / "pass_mark_dip.py"
)
reference = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference)


@functools.cache
def invent(seed, kind):
    # fails on main: "No module named 'app'"
    from app.prices import invent as app_invent

    return app_invent(seed, kind)


class InventTest(unittest.TestCase):
    def test_days_and_shares(self):
        p = invent(1, "random")
        self.assertEqual(len(p.days), 2869)
        self.assertEqual(p.days[0], datetime.date(2016, 1, 4))
        self.assertEqual(p.days[-1], datetime.date(2026, 12, 31))
        self.assertFalse(any(d.weekday() >= 5 for d in p.days))
        self.assertEqual(sum(d <= datetime.date(2024, 10, 31) for d in p.days), 2304)
        self.assertEqual(p.shares, [f"S{i:02d}" for i in range(1, 21)])
        self.assertEqual(p.closes.shape, (2869, 20))
        self.assertTrue((p.closes > 0).all())
        self.assertTrue(
            np.all(np.abs(p.closes * 100 - np.round(p.closes * 100)) < 1e-6)
        )
        with self.assertRaises(ValueError):
            invent(1, "flat")

    def test_same_as_the_reference(self):
        for seed in range(1, 6):
            for kind in ("random", "dip"):
                with self.subTest(seed=seed, kind=kind):
                    ok = np.array_equal(
                        invent(seed, kind).closes, reference.prices(seed, kind == "dip")
                    )
                    self.assertTrue(
                        ok,
                        f"seed {seed}, kind {kind}: closes differ from the reference",
                    )
        from app.prices import invent as app_invent

        first = app_invent(1, "random").closes
        self.assertTrue(
            np.array_equal(first, app_invent(1, "random").closes),
            "a second call differs",
        )
        self.assertFalse(
            np.array_equal(first, invent(2, "random").closes), "seed 2 equals seed 1"
        )

    def test_seed_1_closes(self):
        p = invent(1, "random")
        s01 = p.shares.index("S01")
        s20 = p.shares.index("S20")
        c = p.closes
        self.assertEqual(round(float(c[0, s01]), 2), 98.97)
        self.assertEqual(round(float(c[-1, s01]), 2), 56.30)
        self.assertEqual(round(float(c[0, s20]), 2), 102.12)
        self.assertEqual(round(float(c[-1, s20]), 2), 387.54)
        self.assertEqual(round(float(c.min()), 2), 38.20)
        self.assertEqual(round(float(c.max()), 2), 504.31)

    def test_dip_falls(self):
        dip = invent(1, "dip")
        self.assertEqual(dip.seed, 1)
        self.assertEqual(dip.kind, "dip")
        self.assertEqual(sum(len(v) for v in dip.falls.values()), 935)
        self.assertEqual(len(dip.falls["S01"]), 52)
        first_fall = datetime.date(2016, 1, 25)
        self.assertEqual(dip.falls["S01"][0], first_fall)
        t = dip.days.index(first_fall)
        d = dip.closes[:, dip.shares.index("S01")]
        r = invent(1, "random").closes[:, dip.shares.index("S01")]
        self.assertAlmostEqual(
            (d[t] / d[t - 1] - 1) - (r[t] / r[t - 1] - 1), -0.10, delta=0.0001
        )
        self.assertEqual(round(float(d[0]), 2), 98.97)
        self.assertEqual(round(float(d[-1]), 2), 14.87)
        self.assertEqual(
            round(float(dip.closes[-1, dip.shares.index("S20")]), 2), 133.64
        )
        for seed, expected in ((2, 958), (3, 964), (4, 953), (5, 949)):
            with self.subTest(seed=seed):
                total = sum(len(v) for v in invent(seed, "dip").falls.values())
                self.assertEqual(total, expected, f"seed {seed}: falls differ")
        falls = invent(1, "random").falls
        self.assertEqual(sorted(falls), sorted(invent(1, "random").shares))
        self.assertTrue(all(v == [] for v in falls.values()), "random has falls")


if __name__ == "__main__":
    unittest.main()
