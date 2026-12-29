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

`load(path)` refuses a file that lacks `SETTINGS` or one of the three functions
(`<file> has no sell`), that imports anything but `numpy` and `math`
(`<file> imports os: a strategy file may import numpy and math only`), or that uses one of the names
`open`, `eval`, `exec`, `compile`, `__import__`, `globals`, `getattr` (`<file> uses open`). It
reads the file's text for this and does not run it first.

**BBRSI.** The bands: the average and the standard deviation of the last 20 closes, that day
included, the deviation divided by 20 and not by 19; lower = average − 2 deviations, upper =
average + 2. The RSI is Wilder's: on the 15th day, the average rise and the average fall of the
first 14 changes; after that, each average is (the one before × 13 + that day's) / 14; RSI = 100 −
100 / (1 + average rise / average fall), 100 with no fall at all, 50 with no rise and no fall. Buy:
the close is below the lower band and the RSI is under `rsi_buy`. Sell: the RSI is over `rsi_sell`
or the close is above the upper band. A comparison with a band or an RSI that has no value yet is false: on days 15 to
19 the RSI alone can decide to sell.

## The tester, exactly

`run(strategy, prices, settings=None, first=None, amount=1000, cost_rate="0.001")`. Money is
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
      the file's `SETTINGS` and its three functions. A file without `sell` is refused with
      `<file> has no sell`; without `SETTINGS`, `<file> has no SETTINGS`. Red today: there is no
      `app/strategy.py`.
      Test: `StrategyFileTest.test_loads_the_three_parts` and `StrategyFileTest.test_missing_part`
      Plan: P24 "the indicators it needs, when to buy, and when to sell"
- [ ] C02.2 **new** — `load` refuses a file with `import os`, with `from pathlib import Path`, and
      with a call of `open`, each with the line given above, and does not run the file: a file whose
      first line would write a file, and whose second imports `os`, writes nothing. A file that
      imports `numpy` and `math` is read. Red today: there is no `load`.
      Test: `StrategyFileTest.test_refuses_other_imports` and `StrategyFileTest.test_refuses_open`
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
      the profit, each to the cent; the last one marked closed at the end. Red today: there is no
      `app/tester.py`.
      Test: `HandTradesTest.test_three_trades_to_the_cent`
      Plan: P15 "Small trades worked out by hand match to the cent"; P27 "at the next day's closing price"
- [ ] C02.6 **new** — The same run gives the eight values at the close and the eight amounts in the
      market of the table, the profit 39.42, the costs 6.05 and the profit with costs doubled 33.37.
      Red today: there is no `run`.
      Test: `HandTradesTest.test_values_day_by_day`
      Plan: P09 "Every number comes from tested code"; P32 "0.1% of each order"
- [ ] C02.7 **new** — On the same prices: a buy decision on day 8 trades nothing. Buy decisions for
      `AAA` on days 1 and 2 and a sell decision on day 2 give one trade, bought on day 2 at 21.37
      and sold on day 3 at 22.10: proceeds 1,034.16, costs 1.00 + 1.03, profit 32.13. A sell
      decision for a share not held trades nothing. A buy and a sell decision on day 1 for a share
      not held buy it on day 2. Red today: there is no `run`.
      Test: `HandTradesTest.test_decisions_that_do_nothing` and `HandTradesTest.test_both_on_one_day`
      Plan: P27 "with the same amount of money for each trade"
- [ ] C02.8 **new** — With `first` 2024-01-05, the run above has two trades, `AAA` bought on day 6
      and `BBB` on day 5, a profit of −55.81, and five days, the first valued 2,000.00. The strategy
      is still handed all eight days of closes. Red today: `run` takes no `first`.
      Test: `HandTradesTest.test_first_day`
      Plan: P31 "opened once for each locked idea"
- [ ] C02.9 **new** — A strategy whose `buy` gives 7 days for 8 is refused with
      `<file>: buy gave 7 days for 8`, and one that gives a number where True or False is wanted
      with `<file>: buy gave numbers, not yes or no`. Red today: there is no `run`.
      Test: `TesterRefusesTest.test_wrong_shape` and `TesterRefusesTest.test_not_yes_or_no`
      Plan: none — a fault of a strategy file that `plan.md` does not name
- [ ] C02.10 **new** — `run` with `strategies/bbrsi.py` on the invented prices of seed 1 gives 231
      trades for `random` and 351 for `dip`, and with `first` 2024-11-01, 44 and 76. No line of
      `app/tester.py` names a strategy: the same `run` gave the trades of `listed.py` above. Red
      today: there is no `run`.
      Test: `BbrsiTest.test_trades_on_invented_prices`
      Plan: P25 "adding one does not change the tester"
- [ ] C02.11 **new** — In every trade of C02.10's four runs the day bought is the day after the day
      decided, the day sold is after the day bought, the amount bought is 1,000.00, and the profit
      is the proceeds less 1,000.00 and the two costs. Red today: there is no `run`.
      Test: `BbrsiTest.test_every_trade_adds_up`
      Plan: P44 "A signal is traded the next day"
- [ ] C02.12 **new** — The record of a test, as `result.to_dict()`, holds the strategy's file name,
      the settings, the amount, the cost rate, every trade and every day; each amount of money is a
      text with two decimals (`"1097.33"`), so that it reads back the same; written as JSON and
      read again, it equals itself. For the eight days above its `profit` is `"39.42"`. Red today:
      a result has no `to_dict`.
      Test: `RecordOfATestTest.test_round_trip`
      Plan: P01 "and is recorded"
- [ ] C02.13 **new** — `python -m app test tests/strategies/listed.py --prices <the eight days>
      --out result.json` prints `3 trades, profit 39.42 after costs of 6.05` and writes the record;
      with a strategy file `load` refuses, it prints the refusal and exits 1, and writes nothing.
      Red today: `app` knows no `test`.
      Test: `CommandTest.test_test_prints_and_writes` and `CommandTest.test_test_refused_file`
      Plan: P24 "A strategy is one small file"

## The twenty closes of C02.3

44.34, 44.09, 44.15, 43.61, 44.33, 44.83, 45.10, 45.42, 45.84, 46.08, 45.89, 46.03, 45.61, 46.28,
46.28, 46.00, 46.03, 46.41, 46.22, 45.64. On the 20th day the average is 45.4090 and the deviation
0.8532.

## Verify
```bash
python -m unittest discover -s tests
python -m app invent --seed 1 --kind random --out invented-1
python -m app test strategies/bbrsi.py --prices invented-1
```

## Notes
- The tables, C02.7's trade and C02.3's figures were worked out on 29 Dec 2026 by a few lines of
  `decimal` and `numpy` written from `plan.md`, before any code of the app; C02.4's and C02.10's
  counts by `checks/pass_mark_dip.py`. When the code disagrees, find which is wrong.
- **Decided here, not by `plan.md`:** 1,000 a trade; one open trade a share at most; a trade still
  open at the end is closed there; rounding half up to the cent; "costs doubled" as the costs taken
  off once more; the deviation divided by 20; Wilder's RSI. `plan.md` gives the rule's numbers only.
- The reference counts trades as the app must: a trade is counted when it is sold.
- Keep the tester quick: Day 6 runs it on 100 price sets three times, and the kit runs every break
  twice. Work out the decisions for all days at once, as the strategy file's shape allows.
- **Known limit:** `load`'s check of imports and names stops a careless file, not a determined one.
- **Hand-off** H02.1 → Phase 5 (the pairs checker): selling a share that is not owned, and the 2% a
  year to borrow it, with a hand trade whose short sale is still open (`plan.md`, "What can go wrong").
