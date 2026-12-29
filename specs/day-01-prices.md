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
| C | | the checks: C01.6–C01.11 |

Track B leaves the checks to Track C, but not their place: its `check(folder)` gives `[]` for a
folder with `.csv` files, and its `load(folder)` calls `check` first, raises a `ValueError` whose
message is the first problem when there is one, and otherwise gives each share's own days and
closes, so a set whose shares have different days loads. Track C's tests are then red on the
problem lines they expect, not on a missing name.

## The shape, decided here

Python 3.12, the standard library and `numpy`; no other package in `app/`. Tests are `unittest`,
under `tests/`, run by `python -m unittest discover -s tests`. A **price set** is a folder with one
file for each share, `<SHARE>.csv`: a first line `day,close`, then one line a day, oldest first,
`2016-01-04,98.97`, the close with two decimals. Files are written as bytes with `\n` at each line's
end, on Windows too. `save` of an invented set also writes `invented.txt`, one line, `seed 1, random`:
the mark of a set that is not real. `check` and `load` read the `.csv` files only.

`invent(seed, kind)` gives the days, the shares `S01` to `S20`, the closes and, for each share,
the days of its falls (step 4 below; none for `random`): C01.3 counts them. The days are every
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
| more than 4 days on the calendar between two days in a row of the set (a day of the set is one some share has) | `2020-03-11 to 2020-03-17: no prices for 6 days` |
| a close under 60% or over 160% of the day before | `S03: 2019-06-10 closes at 50% of the day before: a split that was not corrected?` |
| a fall of more than 15% in one day, in a listed month of a listed share | `T: 2022-04-11 falls 21%: a spin-off that was not corrected?` |
| a day twice | `S05: 2018-01-09 is there twice` |
| a day before the one above it | `S05: 2018-01-08 comes after 2018-01-09` |
| a close that is no finite number above zero (`nan` and `inf` included) | `S05: 2018-01-09 has the close "0.00"` |
| a Saturday or a Sunday | `S05: 2018-01-06 is a Saturday` |
| a line that is not a date, one comma and a text after it (a text that is no number is the row above), or a first line other than `day,close` | `S05: line 528 reads "2018-01-09"` |
| a folder that is not there, or holds no `.csv`, or whose `.csv` files hold no day at all | `<folder>: no prices` |

The listed spin-offs are `plan.md`'s two: `T` in `2022-04` and `FDX` in `2026-06`.

The limits are compared on the ratio as it is; only the printed percentage is rounded, to the
nearest whole number. A day that is a split is not also a spin-off: it gives the split line only.
A line with a fault of its own (the rows from "a day twice" to "a line that is not…") is reported
once: its day is not also reported missing, a weekend day is missing from no share, and its close
takes no part in the checks of splits and spin-offs. A line is counted from the first line of the
file, the header, as line 1, and a line ends at `\n`: a `\r` just before it is not part of the
line, in `check` as in `load`. A file with a line that cannot be read gives that one problem, its
first such line, and nothing else: its share takes no part in the other checks, and no other
share is reported for days that share lacks. A file holding only its header lacks every day the
other shares have, and is reported so. The problems come share
by share in the order of the names, each share's by day, and the lines about days with no prices
last.

The tests of the checks write a **flat set** of their own: the shares `FDX`, `S03`, `S05`, `S07` and
`T`, each closing at 100.00 on every weekday from 2016-01-04 to 2026-12-31.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [x] C01.1 **new** — `invent(1, "random")` gives 2,869 days, the first 2016-01-04 and the last
      2026-12-31, none a Saturday or a Sunday, 2,304 of them up to 2024-10-31; the shares `S01` to
      `S20`; and every close above zero with whole cents. Red today: there is no `app/prices.py`.
      Test: `InventTest.test_days_and_shares`
      Plan: P14 "Invented prices"
      Evidence: `InventTest.test_days_and_shares` (#6), seen red first on `2ae0f75`'s code.
      broken: C01.1 every day of the week, not weekdays → AssertionError: 4015 != 2869
      broken: C01.1 an unknown kind accepted → AssertionError: ValueError not raised
- [x] C01.2 **new** — For seeds 1 to 5 and both kinds, `invent` gives the same closes as `prices()`
      in `checks/pass_mark_dip.py`, every one of them; a second call with the same seed gives the
      same again; seed 2 gives others than seed 1. For seed 1, `random`: `S01` closes at 98.97 on
      the first day and 56.30 on the last, `S20` at 102.12 and 387.54; the lowest close of the set
      is 38.20 and the highest 504.31. Red today: there is no `app/prices.py`.
      Test: `InventTest.test_same_as_the_reference` and `InventTest.test_seed_1_closes`
      Plan: P14 "Invented prices"
      Evidence: `InventTest.test_same_as_the_reference` and `InventTest.test_seed_1_closes` (#6), seen red first on `2ae0f75`'s code.
      broken: C01.2 a 0.0131 daily movement → AssertionError: False is not true : seed 5, kind dip: closes differ from the reference
      broken: C01.2 a 0.0005 daily drift → AssertionError: 98.98 != 98.97
- [x] C01.3 **new** — For seed 1, `dip`: the falls `invent` gives number 935, 52 of them `S01`'s, the
      first on 2016-01-25; on the day of `S01`'s first fall its return is 0.10 lower than in the `random` set of the same seed, within
      0.0001; `S01` closes at 98.97 on the first day and 14.87 on the last, `S20` at 133.64 on the
      last. Seeds 2 to 5 have 958, 964, 953 and 949 falls; `random` has none. Red today: there is no
      `app/prices.py`.
      Test: `InventTest.test_dip_falls`
      Plan: P14 "Invented prices"
      Evidence: `InventTest.test_dip_falls` (#6), seen red first on `2ae0f75`'s code.
      broken: C01.3 a fall one day in 50 → AssertionError: 1128 != 935
- [x] C01.4 **new** — `save` then `load` gives the same days, shares and closes. `S01.csv` of seed
      1, `random`, starts with the bytes `day,close\n2016-01-04,98.97\n`, ends with
      `2026-12-31,56.30\n`, and holds no `\r`. `load` reads a file whose lines end in `\r\n` as the
      same prices, and still does after Track C. The no-`\r` half bites on Windows only, where text
      mode would add it; CI runs Linux (see Notes). Red today: there is no `save`.
      Test: `SaveLoadTest.test_round_trip` and `SaveLoadTest.test_bytes_and_line_ends`
      Plan: P46 "Prices are saved once"
      Evidence: `SaveLoadTest.test_round_trip` and `SaveLoadTest.test_bytes_and_line_ends` (#8), seen red first on `1c7f86f`'s code.
      broken: C01.4 "\r\n" at each line's end → AssertionError: b'day,close\n2016-01-04,98.97\r' != b'day,close\n2016-01-04,98.97\n'
      broken: C01.4 load skips the first day → AssertionError: Tuples differ: ('S01', 2868, datetime.date(2016, 1, 5), datetime.date(2026, 12, 31)) != ('S01', 2869, datetime.date(2016, 1, 4), datetime.date(2026, 12, 31))
- [x] C01.5 **new** — `python -m app invent --seed 1 --kind random --out <folder>` writes the twenty
      files and `invented.txt` (`seed 1, random`), and prints `invented: 20 shares, 2869 days`;
      `--kind dip` prints the same and writes `seed 1, dip`. `python -m app check <folder>` prints
      `no gaps: 20 shares, 2869 days` and exits 0. A folder that is not there, or holds no `.csv`,
      prints `<folder>: no prices` and exits 1, and `check` on it gives that line as its one
      problem. Red today: there is no `app/__main__.py`.
      Test: `CommandTest.test_invent_then_check` and `CommandTest.test_no_prices`
      Plan: P14 "Invented prices"
      Evidence: `CommandTest.test_invent_then_check` and `CommandTest.test_no_prices` (#8), seen red first on `1c7f86f`'s code.
      broken: C01.5 invented.txt without the kind → AssertionError: b'seed 1\n' != b'seed 1, random\n'
      broken: C01.5 a folder with no .csv passes → AssertionError: 'nothing-here: no price\n' != 'nothing-here: no prices\n'
      broken: C01.5 load reads a folder check refuses → AssertionError: ValueError not raised
- [x] C01.6 **new** — With the line of 2020-03-11 taken out of `S07.csv` of the flat set, `check`
      gives exactly `S07: 2020-03-11 is missing`. With the lines of 2020-03-12, 13 and 16 taken out
      of all five files, it gives exactly `2020-03-11 to 2020-03-17: no prices for 6 days`. With
      2020-03-13, a Friday, taken out of all five (Thursday to Monday, 4 days), it gives nothing.
      `python -m app check` on the first case prints `S07: 2020-03-11 is missing` as its one line
      and exits 1. Red today: `check` reports no problem.
      Test: `CheckTest.test_missing_day`, `CheckTest.test_days_with_no_prices` and
      `CommandTest.test_check_prints_problems`
      Plan: P16 "a missing day"
      Evidence: `CheckTest.test_missing_day` and `CheckTest.test_days_with_no_prices` and `CommandTest.test_check_prints_problems` (#9), seen red first on `a96bd43`'s code.
      broken: C01.6 no day is missing → AssertionError: False is not true : [] != ['S07: 2020-03-11 is missing']
      broken: C01.6 a gap of 6 days passes → AssertionError: False is not true : [] != ['2020-03-11 to 2020-03-17: no prices for 6 days']
      broken: C01.6 the command prints another line → AssertionError: 'S07: 2020-03-11 IS MISSING\n' != 'S07: 2020-03-11 is missing\n'
- [x] C01.7 **new** — With every close of `S03` from 2019-06-10 on set to 50.00, `check` gives
      exactly `S03: 2019-06-10 closes at 50% of the day before: a split that was not corrected?`;
      set to 200.00, `… closes at 200% of the day before: …`; set to 59.60, `… closes at 60% of
      the day before: …`; set to 61.00, or to 159.00, it gives nothing. Red today: `check` reports no problem.
      Test: `CheckTest.test_split`
      Plan: P16 "a share split"
      Evidence: `CheckTest.test_split` (#9), seen red first on `a96bd43`'s code.
      broken: C01.7 the split limit at 59% → AssertionError: False is not true : [] != ['S03: 2019-06-10 closes at 60% of the day before: a split that was not corrected?']
- [x] C01.8 **new** — With every close of `T` from 2022-04-11 on set to 79.00, `check` gives
      exactly `T: 2022-04-11 falls 21%: a spin-off that was not corrected?`; with `FDX` set so from
      2026-06-01, the same line for `FDX` and that day; with `T` set to 84.60, `T: 2022-04-11 falls
      15%: …`; with `T` set to 50.00, the split line of C01.7 for `T` and that day only. It gives nothing for `T` set to 86.00 from
      2022-04-11, for `T` set to 79.00 from 2022-05-02, and for `S03` set to 79.00 from 2022-04-11.
      Red today: `check` reports no problem.
      Test: `CheckTest.test_spin_off`
      Plan: P45 "these two dates are checked by a program"; P16 "a spin-off"
      Evidence: `CheckTest.test_spin_off` (#9), seen red first on `a96bd43`'s code.
      broken: C01.8 the spin-off limit at 16% → AssertionError: False is not true : [] != ['T: 2022-04-11 falls 15%: a spin-off that was not corrected?']
- [x] C01.9 **new** — Each of these, done to `S05.csv` of the flat set, gives its line from the
      table above and nothing else: a second line for 2018-01-09, right after the first; the lines
      of 2018-01-08 and 2018-01-09 swapped; the close of 2018-01-09 written `0.00`, `abc`, `nan` or `inf`
      (`S05: 2018-01-09 has the close "abc"`, and so for `nan` and `inf`); a line `2018-01-06,100.00` put
      between those of 2018-01-05 and 2018-01-08; the header written `date,close`
      (`S05: line 1 reads "date,close"`); the line of 2018-01-09 written `2018-01-09`, with no
      comma (`S05: line 528 reads "2018-01-09"`). With `S05.csv`
      holding only `day,close\n`, `check` gives 2,869 lines, the first `S05: 2016-01-04 is missing`;
      with all five files so, `<folder>: no prices` as its one problem. Red today: `check` reports no problem.
      Test: `CheckTest.test_a_day_twice`, `CheckTest.test_days_out_of_order`,
      `CheckTest.test_close_not_a_price`, `CheckTest.test_weekend_day`,
      `CheckTest.test_line_not_read` and `CheckTest.test_header_only`
      Plan: none — faults of a file that `plan.md` does not name; the tester must not run on them
      Evidence: `CheckTest.test_a_day_twice` and `CheckTest.test_days_out_of_order` and `CheckTest.test_close_not_a_price` and `CheckTest.test_weekend_day` and `CheckTest.test_line_not_read` and `CheckTest.test_header_only` (#9), seen red first on `a96bd43`'s code.
      broken: C01.9 a day twice passes → AssertionError: False is not true : [] != ['S05: 2018-01-09 is there twice']
      broken: C01.9 a day out of order passes → AssertionError: False is not true : [] != ['S05: 2018-01-08 comes after 2018-01-09']
      broken: C01.9 a close "abc" reads as 1.00 → AssertionError: False is not true : ['S05: 2018-01-09 closes at 1% of the day before: a split that was not corrected?', 'S05: 2018-01-10 closes at 10000% of the day before: a split that was not corrected?'] != ['S05: 2018-01-09 has the close "abc"']
      broken: C01.9 a Saturday passes → AssertionError: False is not true : ['FDX: 2018-01-06 is missing', 'S03: 2018-01-06 is missing', 'S07: 2018-01-06 is missing', 'T: 2018-01-06 is missing'] != ['S05: 2018-01-06 is a Saturday']
      broken: C01.9 the header date,close passes → AssertionError: False is not true : [] != ['S05: line 1 reads "date,close"']
      broken: C01.9 a set of no day has prices → AssertionError: False is not true : not the one no-prices line
- [x] C01.10 **new** — `load` on the folder of C01.6's first case raises a `ValueError` whose
      message is exactly `S07: 2020-03-11 is missing`, and on a clean folder raises none. Red
      today: Track B's `check` reports no problem, so `load` reads the faulty folder.
      Test: `SaveLoadTest.test_load_refuses_a_faulty_set`
      Plan: P16 "are each caught"
      Evidence: `SaveLoadTest.test_load_refuses_a_faulty_set` (#9), seen red first on `a96bd43`'s code.
      broken: C01.10 load reads a faulty set → AssertionError: ValueError not raised
- [x] C01.11 **new** — On the flat set with three faults at once (`S07`'s line of 2020-03-11 taken
      out, every close of `S03` from 2019-06-10 on set to 50.00, and the lines of 2020-03-12, 13
      and 16 taken out of all five files), `check` gives exactly these three lines in this order:
      `S03: 2019-06-10 closes at 50% of the day before: a split that was not corrected?`,
      `S07: 2020-03-11 is missing`, `2020-03-11 to 2020-03-17: no prices for 6 days`; and `load`
      raises a `ValueError` whose message is the first of them. Red today: Track B's `check`
      reports no problem.
      Test: `CheckTest.test_order_of_problems`
      Plan: P16 "are each caught"
      Evidence: `CheckTest.test_order_of_problems` (#9), seen red first on `a96bd43`'s code.
      broken: C01.11 shares in reverse order → AssertionError: False is not true : ['S07: 2020-03-11 is missing', 'S03: 2019-06-10 closes at 50% of the day before: a split that was not corrected?', '2020-03-11 to 2020-03-17: no prices for 6 days'] != ['S03: 2019-06-10 closes at 50% of the day before: a split that was not corrected?', 'S07: 2020-03-11 is missing', '2020-03-11 to 2020-03-17: no prices for 6 days']
      broken: C01.11 a share s problems not by day → AssertionError: False is not true : ['S05: 2018-01-09 has the close "abc"', 'S05: 2016-01-05 is missing'] != ['S05: 2016-01-05 is missing', 'S05: 2018-01-09 has the close "abc"']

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
- **Known limit:** three hand-made inputs have no stated result and no case: a last line with no
  final `\n`, a file of zero bytes, and an empty close (`2018-01-09,`). `save` never writes them;
  Track C picks a result and its PR says which (the spec-auditor's second recheck).
- **Assumed** — FedEx's spin-off is in June 2026 and AT&T's in April 2022: the months read from
  `plan.md`; the day 2022-04-11 in C01.8, the first trading day after the split-off of 8 April
  2022, is from memory and only an example, since the check works by the month. Not checked
  against any price. not run: the maintainer, at the download (Day 3).
- **Assumed** — `random.Random(seed).getrandbits(n)` gives the same bits on Python 3.12 and 3.13,
  on Windows and on Linux, and `+`, `×`, `sqrt` and numpy's `sum`, `cumprod` and `round` give the
  same last digit there, where `gauss`, `exp` and `log` may not: `python -c "import random,
  hashlib; print(hashlib.sha256(random.Random(1).getrandbits(32*2869*41*4).to_bytes(16*2869*41,
  'little')).hexdigest()[:16])"` → `7e8ff16948cd06fe` on Python 3.13.5, numpy 2.5.5, Linux, where
  every number of C01.2 and C01.3 matched `prices()` (the spec-auditor and this spec change). not run: Python 3.12 (CI runs
  it on Linux, at Track A's pull request) and Windows (the maintainer, before Track A merges:
  `python -m unittest discover -s tests -p test_prices.py`, and again before Track B merges for
  C01.4's `\r` half, which bites on Windows only).
- `checks/` is not the app: nothing under `app/` imports it. Only `tests/` reads it, for C01.2.
- Tests write price sets into a temporary folder, never into the repository.
- **Hand-off** H01.1 → the maintainer: before Day 1, the kit's set-up, and a folder for real prices
  and the key outside the repository that the driver's sessions cannot read (`plan.md`, rule 5):
  nothing in the repository enforces it (`.claude/settings.json` holds hooks only, and no guard
  names that folder), so a deny rule in the maintainer's own settings is theirs to add before
  Day 3 writes the download. Also `plan.md`'s two items before Phase 0, owned by no Day: the hour
  on whether a ready-made tester (Backtrader, Lean, vectorbt) does the tester's job (`plan.md`,
  "Worth an hour before Phase 0"), and the one look at what the Alpaca account says of its terms
  (`plan.md` gives it no date; `specs/map.md` puts it before Phase 0). Say in Day 1's
  close whether each was done or dropped.
- **Hand-off** H01.2 → Day 3's spec-auditor: `plan.md` says the newer prices run to 31 December
  2026, "so the download comes after that day", but nothing in Day 3's spec stops a download with
  `--end 2026-12-31` before that day has passed, and Day 1's check only sees gaps between days a
  set has, not a set that ends early. Day 3's spec change decides which refuses it (the plan-auditor,
  29 Dec 2026).
- **Defect** D01.1 — found: auditor · at: audit · cause: spec · made: Day 01 · catchable: auditor ·
  C01.3's Red today said "`invent` knows no `dip`", but Track A writes it with C01.1 and C01.2,
  when there is no `app/prices.py`; C01.2's "there is no `invent`" had the same fault. Both now
  say there is no `app/prices.py` (this spec change).
- **Defect** D01.2 — found: auditor · at: audit · cause: spec · made: Day 01 · catchable: auditor ·
  C01.3 counted falls that neither `invent` nor `prices()` gave, so its test would have had to
  re-derive step 4; `invent` now gives each share's fall days (this spec change).
- **Defect** D01.3 — found: auditor · at: audit · cause: spec · made: Day 01 · catchable: auditor ·
  the Red today of C01.6 to C01.10 held only if Track B left a `check` that gives `[]` and a
  `load` that calls it, which the spec did not say; it does now, and C01.10 names the
  `ValueError` and the exact message (this spec change).
- **Defect** D01.4 — found: auditor · at: audit · cause: spec · made: Day 01 · catchable: auditor ·
  C01.6 claimed the command prints each problem and exits 1, but named only tests of the
  function; `CommandTest.test_check_prints_problems` is now in its Test line (this spec change).
- **Defect** D01.5 — found: auditor · at: audit · cause: spec · made: Day 01 · catchable: auditor ·
  the order of the problems and `load`'s "first problem" were rules no case tested, each case
  giving one line; C01.11 gives three at once (this spec change).
- **Defect** D01.6 — found: auditor · at: audit · cause: spec · made: Day 01 · catchable: auditor ·
  the spec did not say whether the limits are compared before or after the percentage is
  rounded, nor whether a 50% close in a spin-off month gives one line or two; it says both now,
  with the cases 59.60, 84.60 and `T` at 50.00 (this spec change).
- **Defect** D01.7 — found: auditor · at: audit · cause: spec · made: Day 01 · catchable: auditor ·
  C01.9 did not say where the second 2018-01-09 line and the Saturday's line go, and appended at
  the end either would also be out of order; it says where now, and writes out the `abc` line
  (this spec change).
- **Defect** D01.8 — found: auditor · at: audit · cause: spec · made: Day 01 · catchable: auditor ·
  inputs in scope had no result: a line that cannot be read, another header, a file with only its
  header, `nan` and `inf`, `check` on a folder with no prices, and `invent --kind dip`; each has
  one now (the table, its rules, C01.5 and C01.9; this spec change).
- **Defect** D01.9 — found: auditor · at: audit · cause: spec · made: Day 01 · catchable: auditor ·
  "the same on every computer" rested on assumptions about Python and numpy the Notes did not
  list, and C01.4's `\r` half bites on Windows only while CI runs Linux; an Assumed line names
  both and who runs them (this spec change).
- **Defect** D01.10 — found: auditor · at: audit · cause: spec · made: Day 01 · catchable: auditor ·
  the Assumed line said AT&T's day 2022-04-11 was read from `plan.md`, which names only April
  2022 (this spec change).
- **Defect** D01.11 — found: auditor · at: audit · cause: spec · made: Day 01 · catchable: auditor ·
  `plan.md`'s two items before Phase 0 (a ready-made tester, the Alpaca terms) were in no
  hand-off; H01.1 names them now (this spec change).
- **Defect** D01.12 — found: auditor · at: recheck · cause: spec · made: Day 01 · catchable: auditor ·
  the new header row made a `\r\n` file's first line `day,close\r` a fault, which would have
  turned C01.4's `\r\n` half red at Track C; a `\r` before `\n` is now not part of the line
  (this spec change).
- **Defect** D01.13 — found: auditor · at: recheck · cause: spec · made: Day 01 · catchable: auditor ·
  "between two days of the set" did not say whether a day of the set is one some share has or
  one every share has, and C01.11's 6 days hold only for the first; the table says so now (this
  spec change).
- **Defect** D01.14 — found: auditor · at: recheck · cause: spec · made: Day 01 · catchable: auditor ·
  a close `abc` matched both the bad-close row and the new unreadable-line row; the second now
  leaves a text after one comma to the first (this spec change).
- **Defect** D01.15 — found: auditor · at: recheck · cause: spec · made: Day 01 · catchable: auditor ·
  D01.8 said a header-only file and `inf` had a result, but no case tested them, and a folder of
  header-only files would have printed "no gaps: 5 shares, 0 days"; C01.9 has both cases now,
  and such a folder is `<folder>: no prices` (this spec change).
- **Defect** D01.16 — found: auditor · at: recheck · cause: spec · made: Day 01 · catchable: auditor ·
  this spec change's first draft placed the Alpaca look "near the end" of `plan.md`, which gives
  it no date, called C01.4's `\r\n`-reading half Windows-only, and hashed 32×2869×41 bytes of
  bits that are half that long, so the hash took in zero padding; each is corrected (this spec
  change).
- **Defect** D01.17 — found: auditor · at: recheck · cause: spec · made: Day 01 · catchable: auditor ·
  C01.9's header-only cases, added by this spec change, named no test; `CheckTest.test_header_only`
  is in its Test line now (this spec change).
- **Defect** D01.18 — found: driver reviewer · at: spec-change PR · cause: process · made: Day 01 ·
  catchable: spec-change PR · this spec change added C01.11 but left the index of days in
  `specs/README.md` at 10 criteria for Day 1; it says 11 now (this spec change).
- **Defect** D01.19 — found: track-reviewer · at: Track A brief · cause: process · made: Day 01 ·
  catchable: track-reviewer · Track A's brief imported `app` at the top of the test module, so on
  `main` CI's "Track tests seen red" would see a module that did not load, not a failed test; the
  import is now inside each test (Track A).
- **Defect** D01.20 — found: track-reviewer · at: Track A brief · cause: spec · made: Day 01 ·
  catchable: auditor · the spec's In scope names no `tests/__init__.py`, but CI's "Track tests seen
  red" discovers with `top_level_dir='.'`, which refuses a `tests/` that is not a package, so every
  `Test:` name would match no test; Track A adds the empty file (Track A).
- **Defect** D01.21 — found: track-reviewer · at: Track A brief · cause: process · made: Day 01 ·
  catchable: track-reviewer · Track A's brief gave `invent`'s result no seed or kind, which Track B's
  `invented.txt` needs; `Prices` carries both now (Track A).
- **Defect** D01.22 — found: track-reviewer · at: Track A diff · cause: process · made: Day 01 ·
  catchable: track-reviewer · the planned break of the close's rounding against
  `test_seed_1_closes` could not turn it red, since the test rounds to cents itself; that break
  moves the daily drift instead (Track A).
- **Defect** D01.23 — found: track-reviewer · at: Track A diff · cause: process · made: Day 01 ·
  catchable: track-reviewer · Track A's brief had `invent` refuse an unknown kind but no test of it;
  `test_days_and_shares` now asks for a `ValueError` (Track A).
- **Defect** D01.24 — found: track-reviewer · at: Track A diff · cause: process · made: Day 01 ·
  catchable: track-reviewer · Track A's PR draft called the tests on `main` failed; they end in
  errors, each raising "No module named 'app'" inside the test (Track A).
- **Defect** D01.25 — found: track-reviewer · at: Track B brief · cause: process · made: Day 01 ·
  catchable: track-reviewer · Track B's brief gave seen-red.py its three reasons as one
  alternation, which passes when any one of them shows; the `--expect` now requires all three
  (Track B).
- **Defect** D01.26 — found: track-reviewer · at: Track B brief · cause: process · made: Day 01 ·
  catchable: track-reviewer · Track B's brief expected the error to name `save` but did not say
  which name the test imports first, and `load, save` names `load` on `main`; the tests now
  reach `save` first (Track B).
- **Defect** D01.27 — found: Track B · at: Track B build · cause: process · made: Day 01 ·
  catchable: track-reviewer · the brief's fix for D01.26, `from app.prices import save, load`,
  is an order ruff's I001 refuses, which the style check would fail; the tests import the
  module, `from app import prices as app_prices`, and call `app_prices.save` (Track B).
- **Defect** D01.28 — found: break on purpose · at: Track B diff · cause: process · made: Day 01 ·
  catchable: track-reviewer · `test_round_trip` compared two lists of 2,869 dates, which unittest
  shortens to "[N chars]", so break.py refused its report; it now compares the share, the count
  and the first and last days first (Track B).
- **Defect** D01.29 — found: track-reviewer · at: Track B diff · cause: process · made: Day 01 ·
  catchable: track-reviewer · no Track B test called `load` on a folder `check` refuses, so its
  `ValueError` could go unseen until Track C; `test_no_prices` now asks for it, and a break
  covers it (Track B).
- **Defect** D01.30 — found: track-reviewer · at: Track B diff · cause: process · made: Day 01 ·
  catchable: track-reviewer · `test_bytes_and_line_ends` gave its bytes and its `\r\n` re-read the
  same report, "False is not true", so a replay could not tell which half failed; the bytes are
  compared with `assertEqual` now (Track B).
- **Defect** D01.31 — found: track-reviewer · at: Track B diff · cause: process · made: Day 01 ·
  catchable: track-reviewer · Track B's brief gave `check` an "is not a directory" clause no test
  could see, since a folder not there holds no `.csv`; it is gone (Track B).
- **Defect** D01.32 — found: track-reviewer · at: Track B diff · cause: process · made: Day 01 ·
  catchable: track-reviewer · Track B's PR draft called a folder holding only `invented.txt`
  "beyond the spec", which C01.5 and the spec's shape name; the line is gone (Track B).
- **Defect** D01.33 — found: track-reviewer · at: Track C brief · cause: process · made: Day 01 ·
  catchable: track-reviewer · the brief's seen-red `--expect` had `\\n` inside double quotes,
  which bash turns into a newline character, so seen-red.py would have exited 1 with every test
  red; it is in single quotes now (Track C).
- **Defect** D01.34 — found: track-reviewer · at: Track C brief · cause: process · made: Day 01 ·
  catchable: track-reviewer · the brief's tests compared one-line lists with `assertEqual`, which
  cuts a split line to "[N chars]" that seen-red.py and break.py refuse; they use one
  `assertTrue(got == expected, …)` helper now (Track C).
- **Defect** D01.35 — found: track-reviewer · at: Track C brief · cause: process · made: Day 01 ·
  catchable: track-reviewer · the brief said every `CheckTest` test fails on main on a list,
  but `test_header_only` fails on its length, `0 != 2869`; the `--expect` asks for both now (Track C).
- **Defect** D01.36 — found: track-reviewer · at: Track C brief · cause: spec · made: Day 01 ·
  catchable: auditor · the spec does not say what a folder whose files hold no day but have
  unreadable lines gives; this PR chooses each unreadable line, then `<folder>: no prices` (Track C).
- **Defect** D01.37 — found: track-reviewer · at: Track C diff · cause: process · made: Day 01 ·
  catchable: track-reviewer · Track B's break of C01.5 found a line Track C removed, and the PR
  draft did not say so; it is recorded again on the line that now gives `no prices` (Track C).
- **Defect** D01.38 — found: track-reviewer · at: Track C diff · cause: process · made: Day 01 ·
  catchable: track-reviewer · a folder whose files held no day returned `no prices` and only the
  unreadable lines, dropping a weekend line's problem, wider than the draft said; `no prices` is
  now added after every share's own problems (Track C).
- **Defect** D01.39 — found: track-reviewer · at: Track C diff · cause: process · made: Day 01 ·
  catchable: track-reviewer · no test had two problems of different kinds in one share, so the
  sort by day could go; `test_order_of_problems` has such a share now, and a break covers it
  (Track C).
- **Defect** D01.40 — found: break on purpose · at: Track C diff · cause: process · made: Day 01 ·
  catchable: track-reviewer · the first break of a bad close (`isfinite` taken out) ended in an
  `OverflowError` on `inf`, an error, not a failure; the break reads `abc` as a close instead
  (Track C).
- **Defect** D01.41 — found: break on purpose · at: Track C diff · cause: process · made: Day 01 ·
  catchable: track-reviewer · after the fix of D01.38, the early `no prices` for a folder with no
  `.csv` was dead code that a break could not see; it is gone (Track C).
- **Hand-off** H01.3 → Day 1's close: `specs/map.md` says `plan.md` asks for the Alpaca look before
  Phase 0, but `plan.md` gives it no date; correct the map's wording (the spec-auditor's second
  recheck).
- **Close** (29 Dec 2026): the 11 criteria are ticked, each with its tests, the PR they landed in,
  the commit they were seen red on, and the 24 `broken:` lines of `specs/breaks/day-01.json`, which
  the tracks recorded with `break.py --record` (`break-lines.py --spec`: 24 of 24 agree). Five PRs,
  as expected: #3, #6, #8, #9 and this close.
- **Close** — the Known limit's three hand-made inputs got their results in Track C (#9): a last
  line with no final `\n` reads as it is; a file of zero bytes gives `S05: line 1 reads ""`; an
  empty close gives `S05: 2018-01-09 has the close ""`.
- **Close** — H01.3 is done: `specs/map.md` no longer says `plan.md` puts the Alpaca look before
  Phase 0.
- **Close, a departure** — H01.1 asked this close to say whether the hour on a ready-made tester and
  the look at the Alpaca account's terms were done or dropped, and the deny rule for the folder of
  real prices added. All three are the maintainer's, outside the repository, and nothing in it
  records them: the session that closed cannot say. Carried as H01.4.
- **Close, a departure** — the Assumed line's Windows runs (before Tracks A and B merged) and its
  Python 3.12 run: CI's "Tests" ran Python 3.12 on Linux on #6, #8 and #9; no PR records a run on
  Windows, so C01.4's no-`\r` half is proven on Linux only, where it cannot bite.
- **Hand-off** H01.4 → the maintainer, and Day 3's spec-auditor: say whether the hour on a
  ready-made tester (Backtrader, Lean, vectorbt) and the look at the Alpaca account's terms were
  done or dropped, add the deny rule for the folder of real prices before Day 3 writes the
  download (H01.1), and run `python -m unittest discover -s tests -p test_prices.py` once on
  Windows.
