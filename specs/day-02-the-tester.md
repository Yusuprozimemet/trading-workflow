# Day 02 — The tester: strategy files, next-day trades and costs

**Phase:** 0 · **Depends on:** Day 1 · **Expected PRs:** 5

## Goal
A strategy is one small file; the tester trades its decisions at the next day's close, charges the
costs and writes the record of the test; and three trades worked out by hand match it to the cent.

## In scope
- `app/strategy.py`: reading a strategy file. `strategies/bbrsi.py`: the first one.
- `app/tester.py`: `run`. `app/__main__.py`: the command `test`.
- `tests/strategies/listed.py`: a strategy for tests, which buys and sells on the days its settings list.

## Out of scope
- Selling a share one does not own, and the 2% a year to borrow it — the pairs checker, Phase 5.
- The check for a future price — Day 3. Counting against holding, and the verdict — Day 4.
- Older and newer prices, tries and the lock — Day 5. `run` only takes a first day.
- A strategy file is checked, not locked in: the check of what it imports is a guard, not a sandbox.

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | strategy files and BBRSI: C02.1–C02.4 |
| B | | the tester: C02.5–C02.11 |
| C | | the record of a test and the command: C02.12, C02.13 |

## A strategy file, exactly

```python
SETTINGS = {"band_days": 20, "band_width": 2.0, "rsi_days": 14, "rsi_buy": 30, "rsi_sell": 70}

def indicators(close, settings): ...   # close: numbers, days x shares; gives {"lower": ..., "upper": ..., "rsi": ...}
def buy(close, ind, settings): ...     # True or False for each day and share
def sell(close, ind, settings): ...

CHART = ["lower", "upper"]           # may be left out: the indicators a chart draws (Day 8)
```

`load(path)` gives a `Strategy` with `name` (`<file>`: the path exactly as it was given, as text),
`settings` (the file's `SETTINGS`), `indicators`, `buy`, `sell` and `chart` (the file's `CHART`, or
`[]` when the file leaves it out). It refuses a file that lacks `SETTINGS` or one of the three
functions (`<file> has no sell`), that imports anything but `numpy` and `math`
(`<file> imports os: a strategy file may import numpy and math only`; `from pathlib import Path`
gives `<file> imports pathlib: …` the same way), that
uses one of the names `open`, `eval`, `exec`, `compile`, `__import__`, `globals`, `getattr`
(`<file> uses open`), or that does not parse (`<file> does not parse: line 3`). It reads the file's
text for this and does not run it first. A file with several faults is refused with the first:
a file that does not parse first, then the imports and names in the order of their lines (on
one line, an import before a name), then
the missing parts in the order `SETTINGS`, `indicators`, `buy`, `sell`.

**`listed.py`.** `SETTINGS = {"buy": [[1, 1], [5, 1], [4, 2]], "sell": [[3, 1], [6, 1]]}`: each pair
is a day and a share, both counted from 1 in the order of the closes handed to it (the day of the
table, and the column: `AAA` is 1, `BBB` 2). A pair past the last day or share decides nothing.
On any prices of eight days or more and two shares or more these settings make three trades, as in the table.

**BBRSI.** The bands: the average and the standard deviation of the last 20 closes, that day
included, the deviation divided by 20 and not by 19; lower = average − 2 deviations, upper =
average + 2. The RSI is Wilder's: on the 15th day, the average rise and the average fall of the
first 14 changes; after that, each average is (the one before × 13 + that day's) / 14; RSI = 100 −
100 / (1 + average rise / average fall), 100 with no fall at all, 50 with no rise and no fall. Buy:
the close is below the lower band and the RSI is under `rsi_buy`. Sell: the RSI is over `rsi_sell`
or the close is above the upper band. A comparison with a band or an RSI that has no value yet is false: on days 15 to
19 the RSI alone can decide to sell.

## The tester, exactly

`run(strategy, prices, settings=None, first=None, amount=1000, cost_rate="0.001")`: `strategy` is
what `load` gives, and the record takes the file name from its `name`; `prices` is
`app.prices.Prices`, of which `run` reads `days`, `shares` and `closes`; `settings`, when given,
replaces the file's `SETTINGS` whole and is not merged into it. Money is
`decimal.Decimal`, rounded half up to the cent where it is booked; the number of shares of a trade
is never rounded.

- A decision made on a day is traded at the close of the next day of the prices.
- Buying: `amount` of the share, so `amount / close` shares; the cost is 0.1% of `amount`.
- Selling: all of it; the proceeds are shares × close, to the cent; the cost is 0.1% of the proceeds.
- Holding the share, a buy decision does nothing; not holding it, a sell decision does nothing.
  Both on one day: holding it, it is sold; not holding it, it is bought.
- A decision on the last day is not traded, nor a buy decision on the last day but one: it would
  be bought and closed at the same close. A trade still open on the last day is sold at that
  day's close and marked "closed at the end".
- In the market at a close: `amount` for each trade still open after that day's trades (the
  amount bought, not the trade's value).
- The account starts with `amount` × the number of shares in cash. Its value on a day is the cash
  plus each open trade's shares × close, to the cent.
- With `first`, decisions before that day are not traded, and the days of the test start there. The
  strategy still gets every earlier close, for its bands and RSI.
- The profit is the last value minus the first cash. "With costs doubled" is the profit less the
  costs once more.

## The three trades by hand

Two shares, eight days; `listed.py` decides to buy `AAA` on days 1 and 5 and `BBB` on day 4, and to
sell `AAA` on days 3 and 6.

| Day | Date | AAA | BBB | What happens | Value at the close | In the market |
|---:|---|---:|---:|---|---:|---:|
| 1 | 2024-01-02 | 20.00 | 50.00 | | 2,000.00 | 0 |
| 2 | 2024-01-03 | 21.37 | 49.00 | AAA bought | 1,999.00 | 1,000 |
| 3 | 2024-01-04 | 22.10 | 48.00 | | 2,033.16 | 1,000 |
| 4 | 2024-01-05 | 23.45 | 47.11 | AAA sold | 2,095.23 | 0 |
| 5 | 2024-01-08 | 23.00 | 46.00 | BBB bought | 2,094.23 | 1,000 |
| 6 | 2024-01-09 | 24.00 | 47.50 | AAA bought | 2,125.84 | 2,000 |
| 7 | 2024-01-10 | 19.99 | 48.25 | AAA sold | 1,974.23 | 1,000 |
| 8 | 2024-01-11 | 20.50 | 51.30 | BBB closed at the end | 2,039.42 | 0 |

| Trade | Bought at | Sold at | Proceeds | Costs | Profit |
|---|---:|---:|---:|---:|---:|
| AAA | 21.37 | 23.45 | 1,097.33 | 1.00 + 1.10 | 95.23 |
| AAA | 24.00 | 19.99 | 832.92 | 1.00 + 0.83 | −168.91 |
| BBB | 46.00 | 51.30 | 1,115.22 | 1.00 + 1.12 | 113.10 |

Profit 39.42, costs 6.05, with costs doubled 33.37.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [ ] C02.1 **new** — `load` reads `tests/strategies/listed.py` and `strategies/bbrsi.py`, and gives
      the file's `SETTINGS`, its three functions and its `chart`: `["lower", "upper"]` for
      `bbrsi.py`, `[]` for `listed.py`, which leaves `CHART` out. BBRSI's `indicators` gives the keys
      `lower`, `upper` and `rsi` and no other. A file without `sell` is refused with
      `<file> has no sell`; without `SETTINGS`, `<file> has no SETTINGS`. The tests compare each
      message with the path written as `<file>`, so no failure message holds a temporary path
      (`specs/README.md`, a break's report). Red today: there is no `app/strategy.py`.
      Test: `StrategyFileTest.test_loads_the_three_parts` and `StrategyFileTest.test_missing_part`
      Plan: P24 "the indicators it needs, when to buy, and when to sell"
- [ ] C02.2 **new** — `load` refuses a file with `import os`, with `from pathlib import Path`, and
      with a call of `open`, each with the line given above, and does not run the file: a file whose
      first line would write a file, and whose second imports `os`, writes nothing. A file that
      imports `numpy` and `math` is read, and so is one with `import numpy.linalg`. A file with
      `import os; open("x")` on one line is refused with its import. A file with `open` on line 1 and `import os` on line 2 is
      refused with `<file> uses open`; one with a syntax error on line 3, with
      `<file> does not parse: line 3`. Red today: there is no `app/strategy.py`.
      Test: `StrategyFileTest.test_refuses_other_imports`, `StrategyFileTest.test_refuses_open` and
      `StrategyFileTest.test_first_fault_and_syntax`
      Plan: P12 "stay on this computer"
- [ ] C02.3 **new** — On the twenty closes below, BBRSI's RSI from the 15th day on is 70.46, 66.25,
      66.48, 69.35, 66.29, 57.92 (two decimals), and on the 20th day the lower band is 43.7027 and
      the upper 47.1153 (four decimals). Fifteen closes that only rise give an RSI of 100. No day
      before the 20th has a band, and none before the 15th an RSI. Red today: there is no
      `strategies/bbrsi.py`.
      Test: `BbrsiTest.test_rsi_by_hand` and `BbrsiTest.test_bands_by_hand`
      Plan: P26 "the RSI (14 days) is under 30"
- [ ] C02.4 **new** — On the invented prices of seed 1, BBRSI's buy and sell decisions are the same
      as `signals()` of `checks/pass_mark_dip.py` gives, for every day and share: 607 buy decisions
      and 5,786 sell decisions for `random`, 1,245 and 4,115 for `dip`. Red today: there is no
      `strategies/bbrsi.py`.
      Test: `BbrsiTest.test_decisions_same_as_the_reference`
      Plan: P26 "Sell when the RSI is over 70"
- [ ] C02.5 **new** — `run` on the eight days above gives the three trades of the table: the day
      decided, the day and close bought, the day and close sold, the proceeds, the two costs and
      the profit, each to the cent; the last one marked closed at the end. On one share with the
      closes 20.00, 20.00, 20.10 and a buy decision on day 1 and a sell on day 2, the trade's costs
      are 1.00 + 1.01 (1.005 rounded half up; half to even would give 1.00) and its profit 2.99; with
      the closes 7.00, 7.00, 7,000.00, its proceeds are 1,000,000.00 (shares rounded to four
      decimals would give 999,999.70), its costs 1.00 + 1,000.00 and its profit 997,999.00. Red
      today: there is no `app/tester.py`.
      Test: `HandTradesTest.test_three_trades_to_the_cent` and `HandTradesTest.test_rounding`
      Plan: P15 "Small trades worked out by hand match to the cent"; P27 "at the next day's closing price"
- [ ] C02.6 **new** — The same run gives the eight values at the close and the eight amounts in the
      market of the table, the profit 39.42, the costs 6.05 and the profit with costs doubled 33.37.
      Red today: there is no `app/tester.py`.
      Test: `HandTradesTest.test_values_day_by_day`
      Plan: P09 "Every number comes from tested code"; P32 "0.1% of each order"
- [ ] C02.7 **new** — On the same prices: a buy decision on day 8 trades nothing. Buy decisions for
      `AAA` on days 1 and 2 and a sell decision on day 2 give one trade, bought on day 2 at 21.37
      and sold on day 3 at 22.10: proceeds 1,034.16, costs 1.00 + 1.03, profit 32.13. A sell
      decision for a share not held trades nothing. A buy and a sell decision on day 1 for a share
      not held buy it on day 2. Red today: there is no `app/tester.py`.
      Test: `HandTradesTest.test_decisions_that_do_nothing` and `HandTradesTest.test_both_on_one_day`
      Plan: P27 "with the same amount of money for each trade"
- [ ] C02.8 **new** — With `first` 2024-01-05, the run above has two trades, `AAA` bought on day 6
      and `BBB` on day 5, a profit of −55.81, and five days, the first valued 2,000.00. The strategy
      is still handed all eight days of closes: `listed.py` counts its days from the first close
      it is handed, so these two trades come out only if that is day 1. Red today: there is no
      `app/tester.py`.
      Test: `HandTradesTest.test_first_day`
      Plan: none — the start day the newer prices need (Day 5 opens them once)
- [ ] C02.9 **new** — A strategy whose `buy` gives 7 days for 8 is refused with
      `<file>: buy gave 7 days for 8`, and one that gives a number where True or False is wanted
      with `<file>: buy gave numbers, not yes or no`. Red today: there is no `app/tester.py`.
      Test: `TesterRefusesTest.test_wrong_shape` and `TesterRefusesTest.test_not_yes_or_no`
      Plan: none — a fault of a strategy file that `plan.md` does not name
- [ ] C02.10 **new** — `run` with `strategies/bbrsi.py` on the invented prices of seed 1 gives 231
      trades for `random` and 351 for `dip`, and with `first` 2024-11-01, 44 and 76. No line of
      `app/tester.py` names a strategy: the test reads its text and finds none of `bbrsi`, `listed`
      and `strategies/`, and the same `run` gave the trades of `listed.py` above. Red today: there
      is no `app/tester.py`.
      Test: `BbrsiTest.test_trades_on_invented_prices`
      Plan: P25 "adding one does not change the tester"
- [ ] C02.11 **new** — In every trade of C02.10's four runs the day bought is the day after the day
      decided, the day sold is after the day bought, the amount bought is 1,000.00, and the profit
      is the proceeds less 1,000.00 and the two costs. Red today: there is no `app/tester.py`.
      Test: `BbrsiTest.test_every_trade_adds_up`
      Plan: P44 "A signal is traded the next day"
- [ ] C02.12 **new** — The record of a test, as `result.to_dict()`, holds the strategy's file name,
      the settings, the amount, the cost rate, every trade and every day; each amount of money is a
      text with two decimals (`"1097.33"`), so that it reads back the same; written as JSON and
      read again, it equals itself. For the eight days above its `profit` is `"39.42"`. Red today:
      a result has no `to_dict` (Track B leaves none; Track C adds it).
      Test: `RecordOfATestTest.test_round_trip`
      Plan: P01 "and is recorded"
- [ ] C02.13 **new** — `python -m app test tests/strategies/listed.py --prices <the eight days>
      --out result.json` prints `3 trades, profit 39.42 after costs of 6.05` and writes the record;
      with a strategy file `load` refuses, it prints the refusal and exits 1, and writes nothing.
      `--prices` is read with `app.prices.load` into a `Prices` (shares in file-name order, `seed`
      `None`, `kind` `"folder"`, no falls): a folder Day 1's `check` refuses, one whose shares
      have different days among them (`AAA: 2024-01-04 is missing`), prints its first problem,
      exits 1 and writes nothing. Without `--out` it prints
      the line and writes nothing. Red today: `app` knows no `test`.
      Test: `CommandTest.test_test_prints_and_writes`, `CommandTest.test_test_refused_file` and
      `CommandTest.test_test_refused_prices`
      Plan: P24 "A strategy is one small file"

## The twenty closes of C02.3

44.34, 44.09, 44.15, 43.61, 44.33, 44.83, 45.10, 45.42, 45.84, 46.08, 45.89, 46.03, 45.61, 46.28,
46.28, 46.00, 46.03, 46.41, 46.22, 45.64. On the 20th day the average is 45.4090 and the deviation
0.8532.

## Verify
```bash
python -m unittest discover -s tests
python -m app invent --seed 1 --kind random --out invented-1
python -m app test strategies/bbrsi.py --prices invented-1   # prints "231 trades, profit …"
```

## Notes
- The tables, C02.7's trade and C02.3's figures were worked out on 29 Dec 2026 by a few lines of
  `decimal` and `numpy` written from `plan.md`, before any code of the app; C02.4's and C02.10's
  counts by `checks/pass_mark_dip.py`. When the code disagrees, find which is wrong.
- **Decided here, not by `plan.md`:** 1,000 a trade; one open trade a share at most; a trade still
  open at the end is closed there; rounding half up to the cent; "costs doubled" as the costs taken
  off once more; the deviation divided by 20; Wilder's RSI. `plan.md` gives the rule's numbers only.
- The reference counts trades as the app must: a trade is counted when it is sold.
- Keep the tester quick: Day 6 runs it about 3,000 times (27 tries of the tuned idea on each of 100
  sets, and the others), and the kit runs every break twice; at 0.1 s a run that is 5 minutes. Work out the decisions for all days at once, as the strategy file's shape allows.
- Day 1's 24 recorded breaks (`specs/breaks/day-01.json`) each find a text that occurs once:
  Track C's `test` command must not repeat C01.6's line `            print(problem)` in
  `app/__main__.py`, and no track edits a line of `app/prices.py` a break finds. New tests import
  `app.strategy` and `app.tester` inside their methods, as `tests/test_prices.py` does, so that
  `track-red.py` sees each red and not "a test module did not load".
- The tester is built here though `plan.md`'s hour on a ready-made tester (Backtrader, Lean,
  vectorbt) has not been reported (H01.4, the maintainer's): if that hour finds one that does the
  job, the maintainer decides whether Day 2's tester stays.
- **Known limit:** `load`'s check of imports and names stops a careless file, not a determined one.
- **Hand-off** H02.1 → Phase 5 (the pairs checker): selling a share that is not owned, and the 2% a
  year to borrow it, with a hand trade whose short sale is still open (`plan.md`, "What can go wrong").
- **Defect** D02.1 — found: auditor · at: audit · cause: spec · made: Day 02 · catchable: auditor ·
  the record and the refusals named the strategy's file, but nothing `run` received carried it; `load` now gives a `Strategy` with `name` (this spec change).
- **Defect** D02.2 — found: auditor · at: audit · cause: spec · made: Day 02 · catchable: auditor ·
  the type of `prices` that `run` takes was not named, and Day 1 gives two shapes; it is now `Prices`, and C02.13 says how `test --prices` builds one.
- **Defect** D02.3 — found: auditor · at: audit · cause: spec · made: Day 02 · catchable: auditor ·
  `listed.py`'s `SETTINGS` were not written, though a strategy sees no dates or share names and Days 3 and 5 rely on its three trades; they are now, with whether `settings` replaces them.
- **Defect** D02.4 — found: auditor · at: audit · cause: spec · made: Day 02 · catchable: auditor ·
  `<file>` was undefined, and a temporary path in a failure message makes a break unreplayable; it is the path as given, and the tests compare with `<file>`.
- **Defect** D02.5 — found: auditor · at: audit · cause: spec · made: Day 02 · catchable: auditor ·
  Day 8 relies on BBRSI's `CHART` "since Day 2", but no criterion checked it; C02.1 now does, with the keys of `indicators`.
- **Defect** D02.6 — found: auditor · at: audit · cause: spec · made: Day 02 · catchable: auditor ·
  C02.8's Red today said `run` takes no `first`, but Track B writes `run` with `first`; it, and the "no `run`" and "no `load`" lines, now name the missing file.
- **Defect** D02.7 — found: auditor · at: audit · cause: spec · made: Day 02 · catchable: auditor ·
  no case told rounding half up from half to even, or unrounded shares from shares rounded to four decimals; C02.5 has two.
- **Defect** D02.8 — found: auditor · at: audit · cause: spec · made: Day 02 · catchable: auditor ·
  "In the market" was used by C02.6 and Day 4 but never defined; "The tester, exactly" defines it.
- **Defect** D02.9 — found: auditor · at: audit · cause: spec · made: Day 02 · catchable: auditor ·
  C02.13 gave no result for a refused `--prices` folder or a run without `--out`; it does now.
- **Defect** D02.10 — found: auditor · at: audit · cause: spec · made: Day 02 · catchable: auditor ·
  C02.10's "no line names a strategy" had no runnable check, and Verify's last line no expected output; both have them.
- **Defect** D02.11 — found: auditor · at: audit · cause: spec · made: Day 02 · catchable: auditor ·
  C02.2 gave no result for a file with two faults, `from … import`, or a file that does not parse; it does now.
- **Defect** D02.12 — found: auditor · at: audit · cause: spec · made: Day 02 · catchable: auditor ·
  the Notes said Day 6 runs the tester 300 times; it is about 3,000.
- **Defect** D02.13 — found: auditor · at: audit · cause: spec · made: Day 02 · catchable: auditor ·
  C02.8's `Plan:` line quoted P31, which a `first` argument does not deliver; it is `Plan: none` now.
- **Defect** D02.14 — found: auditor · at: recheck · cause: spec · made: Day 02 · catchable: auditor ·
  C02.13's new case, a folder whose shares have different days, gave a message Day 1's `load` never reaches: it refuses such a folder with `<share>: <day> is missing` first; the case now says so.
- **Defect** D02.15 — found: auditor · at: recheck · cause: spec · made: Day 02 · catchable: auditor ·
  C02.2 stated `import numpy.linalg` is read, and the order of faults by line, but no case tested the one and the order within a line was unsaid; both are cases now.
- **Defect** D02.16 — found: auditor · at: recheck · cause: spec · made: Day 02 · catchable: auditor ·
  "three trades on any prices of eight days or more" held only with two shares or more; it says so.
