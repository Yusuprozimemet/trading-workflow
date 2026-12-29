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

    def test_load_refuses_a_faulty_set(self):
        from app import prices as app_prices

        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            edit(tmp, "S07", without("2020-03-11"))
            with self.assertRaises(ValueError) as refused:
                app_prices.load(tmp)
            self.assertEqual(str(refused.exception), "S07: 2020-03-11 is missing")
        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            app_prices.load(tmp)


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

    def test_check_prints_problems(self):
        with tempfile.TemporaryDirectory() as tmp:
            flat_set(pathlib.Path(tmp, "flat"))
            edit(pathlib.Path(tmp, "flat"), "S07", without("2020-03-11"))
            run = run_app(tmp, "check", "flat")
            self.assertEqual(run.stdout, "S07: 2020-03-11 is missing\n")
            self.assertEqual(run.returncode, 1)


FLAT = ("FDX", "S03", "S05", "S07", "T")


def flat_set(folder):
    """Writes the flat set into folder, and gives its days, oldest first."""
    from app import prices as app_prices

    days = app_prices.weekdays(datetime.date(2016, 1, 4), datetime.date(2026, 12, 31))
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    body = "".join(f"{day.isoformat()},100.00\n" for day in days)
    for share in FLAT:
        folder.joinpath(f"{share}.csv").write_bytes(f"day,close\n{body}".encode())
    return days


def edit(folder, share, change):
    """Passes a share's lines, header included, to change, and writes back what it gives."""
    path = pathlib.Path(folder, f"{share}.csv")
    lines = change(path.read_text(encoding="utf-8").splitlines())
    path.write_bytes("".join(f"{line}\n" for line in lines).encode())


def without(*days):
    """A change that takes out the lines of these days."""
    cut = tuple(f"{day}," for day in days)
    return lambda lines: [line for line in lines if not line.startswith(cut)]


def replace(day, texts):
    """A change that puts these lines in place of the line of one day."""

    def change(lines):
        out = []
        for line in lines:
            out.extend(texts if line.startswith(f"{day},") else [line])
        return out

    return change


def swap_with_next(day):
    """A change that swaps the line of a day with the line after it."""

    def change(lines):
        at = next(i for i, line in enumerate(lines) if line.startswith(f"{day},"))
        lines[at], lines[at + 1] = lines[at + 1], lines[at]
        return lines

    return change


def set_from(folder, share, day, close):
    """Sets every close of a share from day on to close, a text such as "50.00"."""

    def change(lines):
        out = [lines[0]]
        for line in lines[1:]:
            date = line.split(",")[0]
            out.append(f"{date},{close}" if date >= day else line)
        return out

    edit(folder, share, change)


class CheckTest(unittest.TestCase):
    def same(self, got, expected):
        # not assertEqual: unittest cuts a long line of its message to "[N chars]"
        self.assertTrue(got == expected, f"{got} != {expected}")

    def test_missing_day(self):
        from app import prices as app_prices

        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            edit(tmp, "S07", without("2020-03-11"))
            self.same(app_prices.check(tmp), ["S07: 2020-03-11 is missing"])

    def test_days_with_no_prices(self):
        from app import prices as app_prices

        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            for share in FLAT:
                edit(tmp, share, without("2020-03-12", "2020-03-13", "2020-03-16"))
            self.same(
                app_prices.check(tmp),
                ["2020-03-11 to 2020-03-17: no prices for 6 days"],
            )
        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            for share in FLAT:
                edit(tmp, share, without("2020-03-13"))
            self.same(app_prices.check(tmp), [])

    def test_split(self):
        from app import prices as app_prices

        for close, pct in (("50.00", 50), ("200.00", 200), ("59.60", 60)):
            with self.subTest(close=close), tempfile.TemporaryDirectory() as tmp:
                flat_set(tmp)
                set_from(tmp, "S03", "2019-06-10", close)
                self.same(
                    app_prices.check(tmp),
                    [
                        (
                            f"S03: 2019-06-10 closes at {pct}% of the day before: "
                            "a split that was not corrected?"
                        )
                    ],
                )
        for close in ("61.00", "159.00"):
            with self.subTest(close=close), tempfile.TemporaryDirectory() as tmp:
                flat_set(tmp)
                set_from(tmp, "S03", "2019-06-10", close)
                self.same(app_prices.check(tmp), [])

    def test_spin_off(self):
        from app import prices as app_prices

        spin = "{}: {} falls {}%: a spin-off that was not corrected?"
        split = "T: 2022-04-11 closes at 50% of the day before: a split that was not corrected?"
        cases = (
            ("T", "2022-04-11", "79.00", [spin.format("T", "2022-04-11", 21)]),
            ("FDX", "2026-06-01", "79.00", [spin.format("FDX", "2026-06-01", 21)]),
            ("T", "2022-04-11", "84.60", [spin.format("T", "2022-04-11", 15)]),
            ("T", "2022-04-11", "50.00", [split]),
            ("T", "2022-04-11", "86.00", []),
            ("T", "2022-05-02", "79.00", []),
            ("S03", "2022-04-11", "79.00", []),
        )
        for share, day, close, expected in cases:
            with (
                self.subTest(share=share, day=day, close=close),
                tempfile.TemporaryDirectory() as tmp,
            ):
                flat_set(tmp)
                set_from(tmp, share, day, close)
                self.same(app_prices.check(tmp), expected)

    def test_a_day_twice(self):
        from app import prices as app_prices

        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            twice = ["2018-01-09,100.00", "2018-01-09,100.00"]
            edit(tmp, "S05", replace("2018-01-09", twice))
            self.same(app_prices.check(tmp), ["S05: 2018-01-09 is there twice"])

    def test_days_out_of_order(self):
        from app import prices as app_prices

        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            edit(tmp, "S05", swap_with_next("2018-01-08"))
            self.same(app_prices.check(tmp), ["S05: 2018-01-08 comes after 2018-01-09"])

    def test_close_not_a_price(self):
        from app import prices as app_prices

        for text in ("0.00", "abc", "nan", "inf"):
            with self.subTest(text=text), tempfile.TemporaryDirectory() as tmp:
                flat_set(tmp)
                edit(tmp, "S05", replace("2018-01-09", [f"2018-01-09,{text}"]))
                self.same(
                    app_prices.check(tmp),
                    [f'S05: 2018-01-09 has the close "{text}"'],
                )

    def test_weekend_day(self):
        from app import prices as app_prices

        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            saturday = ["2018-01-06,100.00", "2018-01-08,100.00"]
            edit(tmp, "S05", replace("2018-01-08", saturday))
            self.same(app_prices.check(tmp), ["S05: 2018-01-06 is a Saturday"])

    def test_line_not_read(self):
        from app import prices as app_prices

        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            edit(tmp, "S05", lambda lines: ["date,close", *lines[1:]])
            self.same(app_prices.check(tmp), ['S05: line 1 reads "date,close"'])
        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            edit(tmp, "S05", replace("2018-01-09", ["2018-01-09"]))
            self.same(app_prices.check(tmp), ['S05: line 528 reads "2018-01-09"'])

    def test_header_only(self):
        from app import prices as app_prices

        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            edit(tmp, "S05", lambda lines: lines[:1])
            problems = app_prices.check(tmp)
            self.assertEqual(len(problems), 2869)
            self.assertEqual(problems[0], "S05: 2016-01-04 is missing")
            self.assertTrue(
                all(
                    p.startswith("S05: ") and p.endswith(" is missing")
                    for p in problems
                ),
                "a problem is not a missing day of S05",
            )
        with tempfile.TemporaryDirectory() as tmp:
            for share in FLAT:
                pathlib.Path(tmp, f"{share}.csv").write_bytes(b"day,close\n")
            self.assertTrue(
                app_prices.check(tmp) == [f"{tmp}: no prices"],
                "not the one no-prices line",
            )

    def test_order_of_problems(self):
        from app import prices as app_prices

        expected = [
            "S03: 2019-06-10 closes at 50% of the day before: a split that was not corrected?",
            "S07: 2020-03-11 is missing",
            "2020-03-11 to 2020-03-17: no prices for 6 days",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            edit(tmp, "S07", without("2020-03-11"))
            set_from(tmp, "S03", "2019-06-10", "50.00")
            for share in FLAT:
                edit(tmp, share, without("2020-03-12", "2020-03-13", "2020-03-16"))
            self.same(app_prices.check(tmp), expected)
            with self.assertRaises(ValueError) as refused:
                app_prices.load(tmp)
            self.assertTrue(
                str(refused.exception) == expected[0],
                "load's message is not check's first problem",
            )
        with tempfile.TemporaryDirectory() as tmp:
            # a share's problems of different kinds still come by day
            flat_set(tmp)
            edit(tmp, "S05", replace("2018-01-09", ["2018-01-09,abc"]))
            edit(tmp, "S05", without("2016-01-05"))
            expected = [
                "S05: 2016-01-05 is missing",
                'S05: 2018-01-09 has the close "abc"',
            ]
            self.same(app_prices.check(tmp), expected)

    def test_inputs_the_spec_leaves_open(self):
        from app import prices as app_prices

        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            pathlib.Path(tmp, "S05.csv").write_bytes(b"")
            self.same(app_prices.check(tmp), ['S05: line 1 reads ""'])
        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            edit(tmp, "S05", replace("2018-01-09", ["2018-01-09,"]))
            self.same(app_prices.check(tmp), ['S05: 2018-01-09 has the close ""'])
        with tempfile.TemporaryDirectory() as tmp:
            flat_set(tmp)
            path = pathlib.Path(tmp, "S05.csv")
            path.write_bytes(path.read_bytes()[:-1])
            self.same(app_prices.check(tmp), [])


if __name__ == "__main__":
    unittest.main()
