# Day 01 — Prices: invented, saved and checked

**Phase:** 0 · **Depends on:** the kit's set-up · **Expected PRs:** 5

## Goal
The app invents price sets from a seed, the same on every computer, saves and reads a price set as
files, and refuses a set with a missing day, a split or a spin-off that was not corrected.

## In scope
- `app/prices.py`: `invent`, `save`, `load`, `check`. `app/__main__.py`: the commands `invent` and `check`.
- `tests/test_prices.py`. `.gitignore`: `invented-*/`.

## Out of scope
- Trades, costs and strategy files — Day 2. The check for a future price, and the download of real
  prices — Day 3.
- A 3-for-2 split (the price falls to 67%): the split check starts at 60%. See Notes.
- Opening, highest and lowest prices, and the volume: every trade is at the closing price, so only
  the close is saved.

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | invented prices: C01.1–C01.3 |
| B | | saving, reading and the two commands: C01.4, C01.5 |
| C | | the checks: C01.6–C01.10 |

## The shape, decided here

Python 3.12, the standard library and `numpy`; no other package in `app/`. Tests are `unittest`,
under `tests/`, run by `python -m unittest discover -s tests`. A **price set** is a folder with one
file for each share, `<SHARE>.csv`: a first line `day,close`, then one line a day, oldest first,
`2016-01-04,98.97`, the close with two decimals. Files are written as bytes with `\n` at each line's
end, on Windows too. `save` of an invented set also writes `invented.txt`, one line, `seed 1, random`:
the mark of a set that is not real. `check` and `load` read the `.csv` files only.

`invent(seed, kind)` gives the days, the shares `S01` to `S20` and the closes. The days are every
weekday from 2016-01-04 to 2026-12-31: 2,869 days, of which 2,304 up to 2024-10-31 and 565 after.
`kind` is `random` or `dip`.

**Invented prices, exactly.** The reference is `prices()` in `checks/pass_mark_dip.py`, written from
`plan.md` on 29 Dec 2026 before any code of the app.

1. Take `random.Random(seed).getrandbits(32 × 2869 × 41 × 4)`, write it as bytes, lowest byte first,
   and read the bytes in order as unsigned 32-bit numbers. Divide each by 2³². They are grouped by
   day, then by block (41 a day), then by four.
2. For each day and block, `z` = (the sum of its four numbers − 2) × √3.
3. The return of share `i` (1 to 20) on a day is `0.0004 + 0.013 × (√0.3 × z[0] + √0.7 × z[i])`:
   block 0 is the movement all shares have in common.
4. `dip` only: share `i` has a fall on a day when the first of the four numbers of block `20 + i`
   is under 1/60. Its return that day is 0.10 lower, and 0.008 higher on each of the next 10 days.
   Falls that overlap add up.
5. A close is 100 × the product of (1 + return) up to that day, rounded to whole cents.

No `gauss`, `exp` or `log`: those may differ in the last digit between Windows and Linux.

**The checks.** `check(folder)` reads the files as they are and gives a list of problems, empty for
a clean set. `load(folder)` gives the prices, and refuses a folder whose check has a problem, with
the first problem as its message.

| Fault | The problem's line |
|---|---|
| a share lacks a day another share has | `S07: 2020-03-11 is missing` |
| more than 4 days on the calendar between two days of the set | `2020-03-11 to 2020-03-17: no prices for 6 days` |
| a close under 60% or over 160% of the day before | `S03: 2019-06-10 closes at 50% of the day before: a split that was not corrected?` |
| a fall of more than 15% in one day, in a listed month of a listed share | `T: 2022-04-11 falls 21%: a spin-off that was not corrected?` |
| a day twice | `S05: 2018-01-09 is there twice` |
| a day before the one above it | `S05: 2018-01-08 comes after 2018-01-09` |
| a close that is no number above zero | `S05: 2018-01-09 has the close "0.00"` |
| a Saturday or a Sunday | `S05: 2018-01-06 is a Saturday` |

The listed spin-offs are `plan.md`'s two: `T` in `2022-04` and `FDX` in `2026-06`.

A percentage is rounded to the nearest whole number. A line with a fault of its own (the last four
rows) is reported once: its day is not also reported missing, a weekend day is missing from no
share, and its close takes no part in the checks of splits and spin-offs. The problems come share
by share in the order of the names, each share's by day, and the lines about days with no prices
last.

The tests of the checks write a **flat set** of their own: the shares `FDX`, `S03`, `S05`, `S07` and
`T`, each closing at 100.00 on every weekday from 2016-01-04 to 2026-12-31.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [ ] C01.1 **new** — `invent(1, "random")` gives 2,869 days, the first 2016-01-04 and the last
      2026-12-31, none a Saturday or a Sunday, 2,304 of them up to 2024-10-31; the shares `S01` to
      `S20`; and every close above zero with whole cents. Red today: there is no `app/prices.py`.
      Test: `InventTest.test_days_and_shares`
      Plan: P14 "Invented prices"
- [ ] C01.2 **new** — For seeds 1 to 5 and both kinds, `invent` gives the same closes as `prices()`
      in `checks/pass_mark_dip.py`, every one of them; a second call with the same seed gives the
      same again; seed 2 gives others than seed 1. For seed 1, `random`: `S01` closes at 98.97 on
      the first day and 56.30 on the last, `S20` at 102.12 and 387.54; the lowest close of the set
      is 38.20 and the highest 504.31. Red today: there is no `invent`.
      Test: `InventTest.test_same_as_the_reference` and `InventTest.test_seed_1_closes`
      Plan: P14 "Invented prices"
- [ ] C01.3 **new** — For seed 1, `dip`: the set has 935 falls, 52 of them `S01`'s; on the day of
      `S01`'s first fall its return is 0.10 lower than in the `random` set of the same seed, within
      0.0001; `S01` closes at 98.97 on the first day and 14.87 on the last, `S20` at 133.64 on the
      last. Seeds 2 to 5 have 958, 964, 953 and 949 falls. Red today: `invent` knows no `dip`.
      Test: `InventTest.test_dip_falls`
      Plan: P14 "Invented prices"
- [ ] C01.4 **new** — `save` then `load` gives the same days, shares and closes. `S01.csv` of seed
      1, `random`, starts with the bytes `day,close\n2016-01-04,98.97\n`, ends with
      `2026-12-31,56.30\n`, and holds no `\r`. `load` reads a file whose lines end in `\r\n` as the
      same prices. Red today: there is no `save`.
      Test: `SaveLoadTest.test_round_trip` and `SaveLoadTest.test_bytes_and_line_ends`
      Plan: P46 "Prices are saved once"
- [ ] C01.5 **new** — `python -m app invent --seed 1 --kind random --out <folder>` writes the twenty
      files and `invented.txt` (`seed 1, random`), and prints `invented: 20 shares, 2869 days`; `python -m app check <folder>` prints
      `no gaps: 20 shares, 2869 days` and exits 0. A folder that is not there, or holds no `.csv`,
      prints `<folder>: no prices` and exits 1. Red today: there is no `app/__main__.py`.
      Test: `CommandTest.test_invent_then_check` and `CommandTest.test_no_prices`
      Plan: P14 "Invented prices"
- [ ] C01.6 **new** — With the line of 2020-03-11 taken out of `S07.csv` of the flat set, `check`
      gives exactly `S07: 2020-03-11 is missing`. With the lines of 2020-03-12, 13 and 16 taken out
      of all five files, it gives exactly `2020-03-11 to 2020-03-17: no prices for 6 days`. With
      2020-03-13, a Friday, taken out of all five (Thursday to Monday, 4 days), it gives nothing.
      The command prints each problem on a line and exits 1. Red today: `check` reports no problem.
      Test: `CheckTest.test_missing_day` and `CheckTest.test_days_with_no_prices`
      Plan: P16 "a missing day"
- [ ] C01.7 **new** — With every close of `S03` from 2019-06-10 on set to 50.00, `check` gives
      exactly `S03: 2019-06-10 closes at 50% of the day before: a split that was not corrected?`;
      set to 200.00, `… closes at 200% of the day before: …`; set to 61.00, or to 159.00, it gives
      nothing. Red today: `check` reports no problem.
      Test: `CheckTest.test_split`
      Plan: P16 "a share split"
- [ ] C01.8 **new** — With every close of `T` from 2022-04-11 on set to 79.00, `check` gives
      exactly `T: 2022-04-11 falls 21%: a spin-off that was not corrected?`; with `FDX` set so from
      2026-06-01, the same line for `FDX` and that day. It gives nothing for `T` set to 86.00 from
      2022-04-11, for `T` set to 79.00 from 2022-05-02, and for `S03` set to 79.00 from 2022-04-11.
      Red today: `check` reports no problem.
      Test: `CheckTest.test_spin_off`
      Plan: P45 "these two dates are checked by a program"; P16 "a spin-off"
- [ ] C01.9 **new** — Each of these, done to `S05.csv` of the flat set, gives its line from the
      table above and nothing else: a second line for 2018-01-09; the lines of 2018-01-08 and
      2018-01-09 swapped; the close of 2018-01-09 written `0.00`; written `abc`; a line for
      2018-01-06. Red today: `check` reports no problem.
      Test: `CheckTest.test_a_day_twice`, `CheckTest.test_days_out_of_order`,
      `CheckTest.test_close_not_a_price` and `CheckTest.test_weekend_day`
      Plan: none — faults of a file that `plan.md` does not name; the tester must not run on them
- [ ] C01.10 **new** — `load` on the folder of C01.6's first case raises an error whose message is
      `S07: 2020-03-11 is missing`, and on a clean folder raises none. Red today: `load` reads any
      folder.
      Test: `SaveLoadTest.test_load_refuses_a_faulty_set`
      Plan: P16 "are each caught"

## Verify
```bash
python -m unittest discover -s tests
python -m app invent --seed 1 --kind random --out invented-1
python -m app check invented-1
```

## Notes
- The numbers in C01.2 and C01.3 were printed by `checks/pass_mark_dip.py` on 29 Dec 2026, before
  any code of the app. They are the expected values: when the code disagrees, find which is wrong,
  and do not copy the code's output into this spec.
- **Decided here, not by `plan.md`:** Python with `numpy`; one file a share holding the close only;
  the limits of the checks (60% and 160% for a split, 15% for a spin-off, 4 days for a gap). Real
  market days are at most 4 calendar days apart between 2016 and 2026 (a weekend and a holiday).
- **Known limit:** a 3-for-2 split (67%) and a spin-off of under 15% pass the checks. A real share
  can fall more than 15% in a day for other reasons; that is why the spin-off check looks only at
  the listed months.
- **Assumed** — FedEx's spin-off is in June 2026 and AT&T's on 2022-04-11: read from `plan.md`, not
  checked against any price. not run: the maintainer, at the download (Day 3).
- `checks/` is not the app: nothing under `app/` imports it. Only `tests/` reads it, for C01.2.
- Tests write price sets into a temporary folder, never into the repository.
- **Hand-off** H01.1 → the maintainer: before Day 1, the kit's set-up, and a folder for real prices
  and the key outside the repository that the driver's sessions cannot read (`plan.md`, rule 5).
