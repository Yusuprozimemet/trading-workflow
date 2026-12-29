import datetime
import functools
import importlib.util
import os
import pathlib
import subprocess
import sys
import tempfile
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


class SaveLoadTest(unittest.TestCase):
    def test_round_trip(self):
        from app import prices as app_prices

        p = invent(1, "random")
        with tempfile.TemporaryDirectory() as tmp:
            app_prices.save(p, tmp)
            loaded = app_prices.load(tmp)
        self.assertEqual(list(loaded), p.shares)
        for i, share in enumerate(p.shares):
            self.assertIn(share, loaded)
            days, closes = loaded[share]
            self.assertEqual(
                (share, len(days), days[0], days[-1]),
                (share, len(p.days), p.days[0], p.days[-1]),
            )
            self.assertTrue(days == p.days)
            self.assertTrue(np.array_equal(closes, p.closes[:, i]))

    def test_bytes_and_line_ends(self):
        from app import prices as app_prices

        p = invent(1, "random")
        with tempfile.TemporaryDirectory() as tmp:
            app_prices.save(p, tmp)
            s01 = pathlib.Path(tmp, "S01.csv").read_bytes()
            first, last = b"day,close\n2016-01-04,98.97\n", b"2026-12-31,56.30\n"
            self.assertEqual(s01[: len(first)], first)
            self.assertEqual(s01[-len(last) :], last)
            self.assertNotIn(b"\r", s01)
            before = app_prices.load(tmp)
            for path in pathlib.Path(tmp).glob("*.csv"):
                path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
            after = app_prices.load(tmp)
        self.assertEqual(sorted(after), sorted(before))
        for share in before:
            self.assertIn(share, after)
            self.assertTrue(after[share][0] == before[share][0])
            self.assertTrue(np.array_equal(after[share][1], before[share][1]))


def run_app(cwd, *args):
    env = dict(os.environ, PYTHONPATH=str(ROOT))
    return subprocess.run(
        [sys.executable, "-m", "app", *args],
        check=False,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
    )


class CommandTest(unittest.TestCase):
    def test_invent_then_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = run_app(
                tmp, "invent", "--seed", "1", "--kind", "random", "--out", "invented-1"
            )
            self.assertEqual(run.stdout, "invented: 20 shares, 2869 days\n")
            self.assertEqual(run.returncode, 0)
            folder = pathlib.Path(tmp, "invented-1")
            names = sorted(p.name for p in folder.glob("*.csv"))
            self.assertEqual(names, [f"S{i:02d}.csv" for i in range(1, 21)])
            self.assertTrue((folder / "invented.txt").is_file())
            self.assertEqual(
                (folder / "invented.txt").read_bytes(), b"seed 1, random\n"
            )

            check = run_app(tmp, "check", "invented-1")
            self.assertEqual(check.stdout, "no gaps: 20 shares, 2869 days\n")
            self.assertEqual(check.returncode, 0)

            dip = run_app(
                tmp, "invent", "--seed", "1", "--kind", "dip", "--out", "invented-2"
            )
            self.assertEqual(dip.stdout, "invented: 20 shares, 2869 days\n")
            self.assertEqual(dip.returncode, 0)
            dip_info = pathlib.Path(tmp, "invented-2", "invented.txt")
            self.assertTrue(dip_info.is_file())
            self.assertEqual(dip_info.read_bytes(), b"seed 1, dip\n")

    def test_no_prices(self):
        with tempfile.TemporaryDirectory() as tmp:
            pathlib.Path(tmp, "empty").mkdir()
            notes = pathlib.Path(tmp, "notes")
            notes.mkdir()
            notes.joinpath("invented.txt").write_bytes(b"seed 1, random\n")
            for name in ("nothing-here", "empty", "notes"):
                run = run_app(tmp, "check", name)
                self.assertEqual(run.stdout, f"{name}: no prices\n")
                self.assertEqual(run.returncode, 1)
            from app.prices import check, load

            # a bool, not assertEqual: a failure message must not hold the temporary path
            missing = os.path.join(tmp, "nothing-here")
            self.assertTrue(check(missing) == [f"{missing}: no prices"])
            empty = os.path.join(tmp, "empty")
            self.assertTrue(check(empty) == [f"{empty}: no prices"])
            with self.assertRaises(ValueError) as refused:
                load(empty)
            self.assertTrue(
                str(refused.exception) == f"{empty}: no prices",
                "load's message is not check's first problem",
            )


if __name__ == "__main__":
    unittest.main()
