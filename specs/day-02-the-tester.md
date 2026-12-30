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
- [x] C02.1 **new** — `load` reads `tests/strategies/listed.py` and `strategies/bbrsi.py`, and gives
      the file's `SETTINGS`, its three functions and its `chart`: `["lower", "upper"]` for
      `bbrsi.py`, `[]` for `listed.py`, which leaves `CHART` out. BBRSI's `indicators` gives the keys
      `lower`, `upper` and `rsi` and no other. A file without `sell` is refused with
      `<file> has no sell`; without `SETTINGS`, `<file> has no SETTINGS`. The tests compare each
      message with the path written as `<file>`, so no failure message holds a temporary path
      (`specs/README.md`, a break's report). Red today: there is no `app/strategy.py`.
      Test: `StrategyFileTest.test_loads_the_three_parts` and `StrategyFileTest.test_missing_part`
      Plan: P24 "the indicators it needs, when to buy, and when to sell"
      Evidence: `StrategyFileTest.test_loads_the_three_parts` and `StrategyFileTest.test_missing_part` (#14), seen red first on `3afac0e`'s code.
      broken: C02.1 CHART is not read → AssertionError: False is not true : [] != ['lower', 'upper']
      broken: C02.1 a missing sell passes → AssertionError: KeyError instead of a refusal
      broken: C02.1 the last missing part first → AssertionError: False is not true : '<file> has no sell' != '<file> has no SETTINGS'
- [x] C02.2 **new** — `load` refuses a file with `import os`, with `from pathlib import Path`, and
      with a call of `open`, each with the line given above, and does not run the file: a file whose
      first line would write a file, and whose second imports `os`, writes nothing. A file that
      imports `numpy` and `math` is read, and so is one with `import numpy.linalg`. A file with
      `import os; open("x")` on one line is refused with its import. A file with `open` on line 1 and `import os` on line 2 is
      refused with `<file> uses open`; one with a syntax error on line 3, with
      `<file> does not parse: line 3`. Red today: there is no `app/strategy.py`.
      Test: `StrategyFileTest.test_refuses_other_imports`, `StrategyFileTest.test_refuses_open` and
      `StrategyFileTest.test_first_fault_and_syntax`
      Plan: P12 "stay on this computer"
      Evidence: `StrategyFileTest.test_refuses_other_imports`, `StrategyFileTest.test_refuses_open` and `StrategyFileTest.test_first_fault_and_syntax` (#14), seen red first on `3afac0e`'s code.
      broken: C02.2 import os passes → AssertionError: the file was not refused
      broken: C02.2 from pathlib passes → AssertionError: the file was not refused
      broken: C02.2 numpy.linalg is refused → AssertionError: <file> imports numpy.linalg: a strategy file may import numpy and math only
      broken: C02.2 the file runs before its check → AssertionError: True is not false : the file was run
      broken: C02.2 open passes → AssertionError: FileNotFoundError instead of a refusal
      broken: C02.2 a name before an import on one line → AssertionError: False is not true : '<file> uses open' != '<file> imports os: a strategy file may import numpy and math only'
      broken: C02.2 a parse error gives its column → AssertionError: False is not true : '<file> does not parse: line 16' != '<file> does not parse: line 3'
- [x] C02.3 **new** — On the twenty closes below, BBRSI's RSI from the 15th day on is 70.46, 66.25,
      66.48, 69.35, 66.29, 57.92 (two decimals), and on the 20th day the lower band is 43.7027 and
      the upper 47.1153 (four decimals). Fifteen closes that only rise give an RSI of 100. No day
      before the 20th has a band, and none before the 15th an RSI. Red today: there is no
      `strategies/bbrsi.py`.
      Test: `BbrsiTest.test_rsi_by_hand` and `BbrsiTest.test_bands_by_hand`
      Plan: P26 "the RSI (14 days) is under 30"
      Evidence: `BbrsiTest.test_rsi_by_hand` and `BbrsiTest.test_bands_by_hand` (#14), seen red first on `3afac0e`'s code.
      broken: C02.3 the RSI averages are not Wilder's → AssertionError: False is not true : [70.46, 67.89, 69.29, 73.04, 67.12, 56.12] != [70.46, 66.25, 66.48, 69.35, 66.29, 57.92]
      broken: C02.3 no fall gives an RSI of 0 → AssertionError: False is not true : 0.0 != 100.0
      broken: C02.3 no rise and no fall gives an RSI of 0 → AssertionError: False is not true : 0.0 != 50.0
      broken: C02.3 an RSI of 0 before the 15th day → AssertionError: np.False_ is not true : an RSI before the 15th day
      broken: C02.3 the deviation divided by 19 → AssertionError: False is not true : 43.6583 != 43.7027
- [x] C02.4 **new** — On the invented prices of seed 1, BBRSI's buy and sell decisions are the same
      as `signals()` of `checks/pass_mark_dip.py` gives, for every day and share: 607 buy decisions
      and 5,786 sell decisions for `random`, 1,245 and 4,115 for `dip`. Red today: there is no
      `strategies/bbrsi.py`.
      Test: `BbrsiTest.test_decisions_same_as_the_reference`
      Plan: P26 "Sell when the RSI is over 70"
      Evidence: `BbrsiTest.test_decisions_same_as_the_reference` (#14), seen red first on `3afac0e`'s code.
      broken: C02.4 buy on either condition → AssertionError: False is not true : random: 3504 buy cells differ from the reference
      broken: C02.4 sell on both conditions → AssertionError: False is not true : random: 4588 sell cells differ from the reference
- [x] C02.5 **new** — `run` on the eight days above gives the three trades of the table: the day
      decided, the day and close bought, the day and close sold, the proceeds, the two costs and
      the profit, each to the cent; the last one marked closed at the end. On one share with the
      closes 20.00, 20.00, 20.10 and a buy decision on day 1 and a sell on day 2, the trade's costs
      are 1.00 + 1.01 (1.005 rounded half up; half to even would give 1.00) and its profit 2.99; with
      the closes 7.00, 7.00, 7,000.00, its proceeds are 1,000,000.00 (shares rounded to four
      decimals would give 999,999.70), its costs 1.00 + 1,000.00 and its profit 997,999.00. Red
      today: there is no `app/tester.py`.
      Test: `HandTradesTest.test_three_trades_to_the_cent` and `HandTradesTest.test_rounding`
      Plan: P15 "Small trades worked out by hand match to the cent"; P27 "at the next day's closing price"
      Evidence: `HandTradesTest.test_three_trades_to_the_cent` and `HandTradesTest.test_rounding` (#15), seen red first on `3aa438b`'s code.
      broken: C02.5 rounded half to even → AssertionError: False is not true : AAA cost_sold: Decimal('1.00') != Decimal('1.01')
      broken: C02.5 traded on the day decided → AssertionError: False is not true : 2 != 3
- [x] C02.6 **new** — The same run gives the eight values at the close and the eight amounts in the
      market of the table, the profit 39.42, the costs 6.05 and the profit with costs doubled 33.37.
      Red today: there is no `app/tester.py`.
      Test: `HandTradesTest.test_values_day_by_day`
      Plan: P09 "Every number comes from tested code"; P32 "0.1% of each order"
      Evidence: `HandTradesTest.test_values_day_by_day` (#15), seen red first on `3aa438b`'s code.
      broken: C02.6 in the market counts closed trades → AssertionError: False is not true : [Decimal('0.00'), Decimal('0.00'), Decimal('0.00'), Decimal('1000.00'), Decimal('1000.00'), Decimal('1000.00'), Decimal('2000.00'), Decimal('3000.00')] != [Decimal('0'), Decimal('1000'), Decimal('1000'), Decimal('0'), Decimal('1000'), Decimal('2000'), Decimal('1000'), Decimal('0')]
      broken: C02.6 an open trade valued at the day before → AssertionError: False is not true : [Decimal('2000.00'), Decimal('1934.89'), Decimal('1999.00'), Decimal('2095.23'), Decimal('2118.36'), Decimal('2051.56'), Decimal('1957.93'), Decimal('2039.42')] != [Decimal('2000.00'), Decimal('1999.00'), Decimal('2033.16'), Decimal('2095.23'), Decimal('2094.23'), Decimal('2125.84'), Decimal('1974.23'), Decimal('2039.42')]
- [x] C02.7 **new** — On the same prices: a buy decision on day 8 trades nothing. Buy decisions for
      `AAA` on days 1 and 2 and a sell decision on day 2 give one trade, bought on day 2 at 21.37
      and sold on day 3 at 22.10: proceeds 1,034.16, costs 1.00 + 1.03, profit 32.13. A sell
      decision for a share not held trades nothing. A buy and a sell decision on day 1 for a share
      not held buy it on day 2. Red today: there is no `app/tester.py`.
      Test: `HandTradesTest.test_decisions_that_do_nothing` and `HandTradesTest.test_both_on_one_day`
      Plan: P27 "with the same amount of money for each trade"
      Evidence: `HandTradesTest.test_decisions_that_do_nothing` and `HandTradesTest.test_both_on_one_day` (#15), seen red first on `3aa438b`'s code.
      broken: C02.7 a buy on the last day but one is traded → AssertionError: False is not true : {'buy': [[7, 1]], 'sell': []}: 1 trades, not 0
      broken: C02.7 a held share is kept on both decisions → AssertionError: False is not true : AAA sold: datetime.date(2024, 1, 11) != datetime.date(2024, 1, 4)
      broken: C02.7 a share not held is not bought on both decisions → AssertionError: False is not true : 0 != 1
- [x] C02.8 **new** — With `first` 2024-01-05, the run above has two trades, `AAA` bought on day 6
      and `BBB` on day 5, a profit of −55.81, and five days, the first valued 2,000.00. The strategy
      is still handed all eight days of closes: `listed.py` counts its days from the first close
      it is handed, so these two trades come out only if that is day 1. Red today: there is no
      `app/tester.py`.
      Test: `HandTradesTest.test_first_day`
      Plan: none — the start day the newer prices need (Day 5 opens them once)
      Evidence: `HandTradesTest.test_first_day` (#15), seen red first on `3aa438b`'s code.
      broken: C02.8 the test starts the day after first → AssertionError: False is not true : 1 != 2
      broken: C02.8 a decision before first is traded → AssertionError: False is not true : [('AAA', datetime.date(2024, 1, 3), Decimal('21.37')), ('AAA', datetime.date(2024, 1, 9), Decimal('24.00')), ('BBB', datetime.date(2024, 1, 8), Decimal('46.00'))] != [('AAA', datetime.date(2024, 1, 9), Decimal('24.00')), ('BBB', datetime.date(2024, 1, 8), Decimal('46.00'))]
      broken: C02.8 a first day after the last has a day → AssertionError: False is not true : ([Day(day=datetime.date(2024, 1, 11), value=Decimal('2000.00'), in_market=Decimal('0.00'))], []) != ([], [])
- [x] C02.9 **new** — A strategy whose `buy` gives 7 days for 8 is refused with
      `<file>: buy gave 7 days for 8`, and one that gives a number where True or False is wanted
      with `<file>: buy gave numbers, not yes or no`. Red today: there is no `app/tester.py`.
      Test: `TesterRefusesTest.test_wrong_shape` and `TesterRefusesTest.test_not_yes_or_no`
      Plan: none — a fault of a strategy file that `plan.md` does not name
      Evidence: `TesterRefusesTest.test_wrong_shape` and `TesterRefusesTest.test_not_yes_or_no` (#15), seen red first on `3aa438b`'s code.
      broken: C02.9 the number of days is not checked → AssertionError: the file was not refused
      broken: C02.9 numbers pass for yes or no → AssertionError: TypeError instead of a refusal
- [x] C02.10 **new** — `run` with `strategies/bbrsi.py` on the invented prices of seed 1 gives 231
      trades for `random` and 351 for `dip`, and with `first` 2024-11-01, 44 and 76. No line of
      `app/tester.py` names a strategy: the test reads its text and finds none of `bbrsi`, `listed`
      and `strategies/`, and the same `run` gave the trades of `listed.py` above. Red today: there
      is no `app/tester.py`.
      Test: `BbrsiTest.test_trades_on_invented_prices`
      Plan: P25 "adding one does not change the tester"
      Evidence: `BbrsiTest.test_trades_on_invented_prices` (#15), seen red first on `3aa438b`'s code.
      broken: C02.10 a trade open at the end is not closed → AssertionError: False is not true : random: 227 != 231
      broken: C02.10 the tester names a strategy → AssertionError: True is not false : app/tester.py names 'strategies/'
- [x] C02.11 **new** — In every trade of C02.10's four runs the day bought is the day after the day
      decided, the day sold is after the day bought, the amount bought is 1,000.00, and the profit
      is the proceeds less 1,000.00 and the two costs. Red today: there is no `app/tester.py`.
      Test: `BbrsiTest.test_every_trade_adds_up`
      Plan: P44 "A signal is traded the next day"
      Evidence: `BbrsiTest.test_every_trade_adds_up` (#15), seen red first on `3aa438b`'s code.
      broken: C02.11 the profit leaves out the cost bought → AssertionError: False is not true : random from None: S01 decided 2016-02-02, profit Decimal('22.24') != Decimal('21.24')
      broken: C02.11 the day decided two days before → AssertionError: False is not true : random from None: S01 decided 2016-02-01, bought 2016-02-03 is not the day after
      broken: C02.11 the amount bought is not 1000.00 → AssertionError: False is not true : random from None: S01 decided 2016-02-02, amount Decimal('1001.00')
      broken: C02.11 the day sold is the day before → AssertionError: False is not true : random from None: S12 decided 2026-12-29, sold 2026-12-30 not after
- [x] C02.12 **new** — The record of a test, as `result.to_dict()`, holds the strategy's file name,
      the settings, the amount, the cost rate, every trade and every day; each amount of money is a
      text with two decimals (`"1097.33"`), so that it reads back the same; written as JSON and
      read again, it equals itself. For the eight days above its `profit` is `"39.42"`. Red today:
      a result has no `to_dict` (Track B leaves none; Track C adds it).
      Test: `RecordOfATestTest.test_round_trip`
      Plan: P01 "and is recorded"
      Evidence: `RecordOfATestTest.test_round_trip` (#18), seen red first on `27900ba`'s code.
      broken: C02.12 the amount not to two decimals → AssertionError: False is not true : '1000' != '1000.00'
      broken: C02.12 the profit less the costs → AssertionError: False is not true : '33.37' != '39.42'
      broken: C02.12 the first day left out → AssertionError: 7 != 8
      broken: C02.12 the last trade left out → AssertionError: 2 != 3
      broken: C02.12 no file name → AssertionError: False is not true : None != 'tests/strategies/listed.py'
      broken: C02.12 the settings as given → AssertionError: False is not true : {'buy': ((1, 1),), 'sell': ((3, 1),)} != {'buy': [[1, 1]], 'sell': [[3, 1]]}
      broken: C02.12 the cost rate as money → AssertionError: False is not true : '0.00' != '0.001'
      broken: C02.12 the shares rounded to the cent → AssertionError: False is not true : Decimal('46.79') != Decimal('46.79457182966775854000935891')
      broken: C02.12 a date not as text → AssertionError: False is not true : datetime.date(2024, 1, 2) != '2024-01-02'
- [x] C02.13 **new** — `python -m app test tests/strategies/listed.py --prices <the eight days>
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
      Evidence: `CommandTest.test_test_prints_and_writes`, `CommandTest.test_test_refused_file` and `CommandTest.test_test_refused_prices` (#18), seen red first on `27900ba`'s code.
      broken: C02.13 the line gives the profit with costs doubled → AssertionError: '3 trades, profit 33.37 after costs of 6.05\n' != '3 trades, profit 39.42 after costs of 6.05\n'
      broken: C02.13 the record not written → AssertionError: False is not true : no record.json was written
      broken: C02.13 shares not in file-name order → AssertionError: Lists differ: ['BBB', 'BBB', 'AAA'] != ['AAA', 'AAA', 'BBB']
      broken: C02.13 a refused file exits 0 → AssertionError: 0 != 1
      broken: C02.13 a refused folder exits 0 → AssertionError: 0 != 1
      broken: C02.13 a record written without --out → AssertionError: Lists differ: ['eight', 'record.json', 'result.json'] != ['eight', 'record.json']
      broken: C02.13 a refused file goes on → AssertionError: True is not false : a traceback came with it
      broken: C02.13 a refused folder goes on → AssertionError: True is not false : a traceback came with it

## The twenty closes of C02.3

44.34, 44.09, 44.15, 43.61, 44.33, 44.83, 45.10, 45.42, 45.84, 46.08, 45.89, 46.03, 45.61, 46.28,
46.28, 46.00, 46.03, 46.41, 46.22, 45.64. On the 20th day the average is 45.4090 and the deviation
0.8532.

## Verify
```bash
python -m unittest discover -s tests
python -m app invent --seed 1 --kind random --out invented-1
python -m app test strategies/bbrsi.py --prices invented-1 | cut -d, -f1   # 231 trades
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
- **Defect** D02.17 — found: track-reviewer · at: Track A brief · cause: process · made: Day 02 ·
  catchable: track-reviewer · the brief listed `Strategy`'s fields `indicators`, `buy`, `sell`
  without annotations, and a NamedTuple drops an unannotated name from its fields; each is
  `Callable` now (Track A).
- **Defect** D02.18 — found: track-reviewer · at: Track A brief · cause: process · made: Day 02 ·
  catchable: track-reviewer · the brief's one seen-red run had `--expect` alternating both reds,
  so one class's red would pass for both; it runs once per class, and the run's summary
  `FAILED (failures=3, errors=5)` is checked (Track A); after D02.21, `refusal` turns an import
  failure into a failure, and the summary is `failures=6, errors=2`.
- **Defect** D02.19 — found: track-reviewer · at: Track A diff · cause: process · made: Day 02 ·
  catchable: track-reviewer · no test reached the RSI of 50 with no rise and no fall, an allowed
  `from … import`, a relative import, the order of two missing parts, or six of the seven banned
  names; each has a case now, and breaks cover the first and the order (Track A).
- **Defect** D02.20 — found: track-reviewer · at: Track A diff · cause: process · made: Day 02 ·
  catchable: track-reviewer · a wrong refusal of an allowed file would have reported its temporary
  path, which break.py refuses; `write_and_load` replaces the path with `<file>` (Track A).
- **Defect** D02.21 — found: break on purpose · at: Track A diff · cause: process · made: Day 02 ·
  catchable: track-reviewer · three breaks (a missing `sell`, `open` allowed, the file run before
  its check) ended in an error, not a failure, because the file ran and raised; `refusal` reports
  any other exception as a failure, and the not-run case comes first in its test (Track A).
- **Defect** D02.22 — found: track-reviewer · at: Track A diff · cause: process · made: Day 02 ·
  catchable: track-reviewer · the PR draft's user story claimed an idea cannot reach files or the
  network, which a guard on names does not give (`np.load` passes), and ticked self-check boxes
  before their steps; both corrected (Track A).
- **Defect** D02.23 — found: track-reviewer · at: Track B brief · cause: process · made: Day 02 ·
  catchable: track-reviewer · the brief's refusal tests would have called the tester inside the `try`
  that turns any error into a failure, so on `main` they would have failed with "AssertionError
  instead of a refusal" and not the spec's Red today, while seen-red still passed on the other tests;
  the helper is called before the `try` now (Track B).
- **Defect** D02.24 — found: track-reviewer · at: Track B brief · cause: process · made: Day 02 ·
  catchable: track-reviewer · the brief's order of the refusals ("buy then sell, days then type")
  read two ways; it names buy's days, buy's type, sell's days, sell's type (Track B).
- **Defect** D02.25 — found: track-reviewer · at: Track B brief · cause: process · made: Day 02 ·
  catchable: track-reviewer · the brief's refused strategy files lacked `SETTINGS`, `indicators` and
  `sell`, so `load` would have refused them before `run`; the brief gave the whole file (Track B).
- **Defect** D02.26 — found: Track B · at: Track B brief · cause: process · made: Day 02 ·
  catchable: review · the brief named the test helper `tester()`, and unittest runs every method whose
  name starts with `test` as a test; the implementer named it `runner()` (Track B).
- **Defect** D02.27 — found: self · at: Track B diff · cause: process · made: Day 02 ·
  catchable: review · the breaks on purpose ran before the track-reviewer read the diff, the
  reverse of CLAUDE.md's order (Track B).
- **Defect** D02.28 — found: break on purpose · at: Track B diff · cause: process · made: Day 02 ·
  catchable: review · the first rounding break replaced `ROUND_HALF_UP` with a name the file does not
  import, so the test errored (`FAILED (errors=1)`) and proved nothing; it is re-recorded with the
  text `"ROUND_HALF_EVEN"`, and fails at the cost 1.00 != 1.01 (Track B).
- **Defect** D02.29 — found: track-reviewer · at: Track B diff · cause: process · made: Day 02 ·
  catchable: track-reviewer · no test saw the guard that keeps decisions before `first` untraded
  (C02.8): with it removed, every test still passed; `test_first_day` runs from 2024-01-03 too, where
  day 1's buy of AAA must not trade, and a break removes the guard (Track B).
- **Defect** D02.30 — found: track-reviewer · at: Track B diff · cause: process · made: Day 02 ·
  catchable: track-reviewer · C02.11's day decided, day sold and amount bought had no break, only its
  profit; three breaks cover them now (Track B).
- **Defect** D02.31 — found: track-reviewer · at: Track B diff · cause: process · made: Day 02 ·
  catchable: track-reviewer · the PR said a `first` after the last day gives no days and a profit of 0,
  and no test ran it; `test_first_day` does, with a break (Track B).
- **Defect** D02.32 — found: track-reviewer · at: Track B diff · cause: process · made: Day 02 ·
  catchable: track-reviewer · `test_first_day` left out the closes bought (24.00, 46.00) the brief
  asked for, and the implementer's report did not say so; it checks them now (Track B).
- **Defect** D02.33 — found: track-reviewer · at: Track C brief · cause: process · made: Day 02 ·
  catchable: track-reviewer · the brief named the command test's helper `test_app`, and unittest runs
  every method whose name starts with `test` as a test: it would have errored in every run, beside a
  seen-red that still matched; it is `run_test_command` (Track C). The same mistake as D02.26.
- **Defect** D02.34 — found: track-reviewer · at: Track C brief · cause: process · made: Day 02 ·
  catchable: track-reviewer · the brief did not say that `BbrsiTest.test_trades_on_invented_prices`
  fails on any "strategies/" or "listed" text in the tester's file, a comment included; it does now
  (Track C).
- **Defect** D02.35 — found: track-reviewer · at: Track C brief · cause: process · made: Day 02 ·
  catchable: track-reviewer · the brief asked for `json.loads` in `app/tester.py` and said to change
  no other line, without naming the `import json` it needs; it names it (Track C).
- **Defect** D02.36 — found: track-reviewer · at: Track C diff · cause: process · made: Day 02 ·
  catchable: track-reviewer · `RecordOfATestTest.test_round_trip` was 98 lines, over the limit of 60
  that CI's code-size check holds; its days and trades are checked in two helpers now (Track C).
- **Defect** D02.37 — found: track-reviewer · at: Track C diff · cause: process · made: Day 02 ·
  catchable: track-reviewer · no test saw "without `--out` it writes nothing" (the run listed a folder
  the run could not write to, and the first run had written the same name), nor the shares' file-name
  order, nor a refusal that went on to a traceback, nor the settings' tuples becoming lists; each is
  checked and broken once now (Track C).
- **Defect** D02.38 — found: track-reviewer · at: Track C diff · cause: process · made: Day 02 ·
  catchable: track-reviewer · the PR draft said the refused cases used relative names only, and that
  `main` gained only the subparser; it names the absolute strategy path and the imports now (Track C).
- **Defect** D02.39 — found: break on purpose · at: Track C diff · cause: process · made: Day 02 ·
  catchable: review · the first check that a refusal comes with no traceback compared the whole of
  stderr, so its failure printed the traceback's absolute paths and break.py refused to record it; it
  checks for the word with a fixed message now (Track C).
- **Defect** D02.40 — found: CI · at: close · cause: spec · made: Day 02 · catchable: auditor ·
  Verify's last comment, `# prints "231 trades, profit …"`, is read by the replay as a line the output
  must start with, split at ", ", so no output could match; the line now cuts the output at its first
  comma and wants `231 trades` (the close, #19).
- **Departure** (Track B, D02.27): the breaks on purpose ran before the track-reviewer's read of
  the diff, the reverse of CLAUDE.md's order; that read then found four gaps (D02.29–D02.32), and
  five more breaks were recorded after their fixes.
- **Known limit:** no test sees that the `Prices` the command `test` builds has `seed` `None`,
  `kind` `"folder"` and no falls: the record holds none of them and `run` reads only the days,
  shares and closes (Track C's PR).
- **Hand-off** H02.2 → Day 6's spec-auditor: the Notes ask for about 0.1 s a run; Track B measured
  the tester's own part at about 0.06 s, but a whole BBRSI run on a set of invented prices at 0.12 s
  to 0.5 s, most of it BBRSI's Wilder loop in Python. No criterion measures it; 3,000 runs at 0.5 s
  is 25 minutes.
- **Hand-off** H02.3 → Day 4's spec-auditor: the record's keys (what `to_dict` gives) are what Day 4
  and later read; this spec names the record's contents, not its keys, so Day 4 should name the keys
  it reads from `app/tester.py`'s `to_dict`.
- **Hand-off** H02.4 → the maintainer, for CLAUDE.md: on the WSL checkout every file has mode 777,
  so a local `ruff check .` reports EXE002 on files git holds as `100644`
  (`checks/pass_mark.py`, `checks/pass_mark_dip.py`, `tests/test_requirements.py`); CI does not
  see it. All three tracks met it.
