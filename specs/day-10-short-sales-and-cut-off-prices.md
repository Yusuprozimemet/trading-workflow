# Day 10 — Short sales, and the check for a future price on cut-off prices

**Phase:** 5 · **Depends on:** Day 9 · **Expected PRs:** 6

## Goal
The tester books the sale of a share that is not owned, with its cost to borrow, so that an open
short sale adds nothing to the account's value; and the check for a future price also runs each
strategy on prices cut off after a day, which refuses the cheats that compare shares with each
other.

## In scope
- `app/strategy.py`: a strategy file may have two more functions, `short` and `cover`.
- `app/tester.py`: short sales, the charge to borrow, and the two new fields of a trade.
- `app/future.py`: the cut-off, after the check of today.
- `tests/strategies/`: a listed strategy with short sales, and the strategy files the cut-off is
  tried on.

## Out of scope
- The pairs rule, its strategy file and its planted ideas — Day 11.
- Counting a short sale against holding: a dip or trend idea sells nothing short, and a pairs
  idea is not counted against holding — Day 11 says how a pairs idea is judged.
- The marks of a short sale on a drawing — Day 13.
- Taking today's check out of `app/future.py`: its reasons are in force (C03.1), and the two
  checks together cost about a fifth more than today's alone (4.9 s and 1.0 s for BBRSI on
  `invent(1, "random")`, measured at the audit) — H10.2.
- Checking every day on which a strategy decides to trade, and a planted cheat that acts
  rarely — H10.4, the maintainer's.

## Tracks

| Track | Owner | Work |
|---|---|---|
| 0 | | the tests that pass before and after: C10.7, C10.9, C10.10 |
| A | | `short` and `cover` in a strategy file, and `run` asking them: C10.1, C10.2 |
| B | | the short sale in the tester: C10.3–C10.6, C10.8, and C10.7's break |
| C | | the cut-off: C10.11–C10.13, and the breaks of C10.9 and C10.10 |

Track 0's three holds can only be broken on code that Tracks B and C add, so each break is run,
and its `broken:` line given, in the PR of the track that adds that code.

## The rules, exactly

**The file.** A strategy file may define `short(close, ind, settings)` and
`cover(close, ind, settings)`, each giving True or False for every day and share, as `buy` and
`sell` do. `load` gives a `Strategy` with the two new fields `short` and `cover`, after `chart` and
`None` when not given, so that a `Strategy` built from six values still is one; both are `None`
for a file that has neither. A file with one and not the other is refused:
`<file> has short and no cover`, or `<file> has cover and no short`, with no colon, as `load`
refuses a file today (`<file> has no sell`); `run`'s refusals keep their colon (C10.2).

**The short sale.** One trade a share is open at a time, bought or sold short. On the decisions
of the day before, at a day's close, for each share:

- a share sold short is bought back when `cover` says so; `sell` does nothing to it;
- a share that is held is sold when `sell` says so; `cover` does nothing to it;
- a share with no open trade is bought when `buy` says so; otherwise it is sold short when
  `short` says so. A share whose trade closed that day opens none that day. Like a buy, a short
  sale decided on the last day but one, or later, is not traded.

A short sale sells `amount` ÷ close shares, never rounded, and the cash grows by the amount less
the order's cost (`cost_rate` × amount, to the cent). Each later close while it is open, the day
it is bought back included, adds 0.02 ÷ 252 × shares × that close to what it owes for borrowing,
not rounded. Buying back pays shares × close, to the cent, the order's cost on that sum, and the
borrowing so far, rounded to the cent once. On the last day every open short sale is bought back
(`at_end`). `run` takes `borrow_rate`, `"0.02"` when not given; the 252 days a year are fixed.

**The value.** At a day's close: the cash, plus shares × close for each share held, minus
shares × close for each share sold short, minus what each owes for borrowing so far, each to the
cent. `in_market` is `amount` × the open trades, bought and sold short alike.

**The trade.** A `Trade` and its record gain `side` (`long` or `short`) and `borrow` (the
borrowing paid, `0.00` for a long). For both sides `amount` is what the buy cost and `proceeds`
what the sale brought, `cost_bought` and `cost_sold` the cost of each order, `bought` and `sold`
their days, and `profit` = `proceeds` − `amount` − `cost_bought` − `cost_sold` − `borrow`.
`decided` is the day of the decision that opened the trade. The run's `costs` add the borrowing
to the orders' costs, so `profit_costs_doubled` doubles it too.

**The hand trade.** Two shares, six days, 1,000 a trade, 0.1% an order, 2% a year. `BBB` closes
at 10.00 every day and is never traded. `AAA` is sold short on the decision of day 1 and bought
back on the decision of day 4:

| Day | Date | `AAA` | Trade | Value at the close | In the market |
|---:|---|---:|---|---:|---:|
| 1 | 2024-01-02 | 50.00 | | 2,000.00 | 0 |
| 2 | 2024-01-03 | 50.00 | 20 shares sold short | 1,999.00 | 1,000 |
| 3 | 2024-01-04 | 40.00 | | 2,198.94 | 1,000 |
| 4 | 2024-01-05 | 44.00 | | 2,118.87 | 1,000 |
| 5 | 2024-01-08 | 50.00 | bought back | 1,997.79 | 0 |
| 6 | 2024-01-09 | 50.00 | | 1,997.79 | 0 |

By hand: the sale brings 1,000.00 and costs 1.00, so the cash is 2,999.00 and the value 2,999.00
− 20 × 50.00 = 1,999.00. Borrowing: 0.02 ÷ 252 × 800 = 0.0635 on day 3, + 0.0698 (on 880) =
0.1333 on day 4, + 0.0794 (on 1,000) = 0.2127 on day 5: 0.06, 0.13 and 0.21 to the cent. Day 3:
2,999.00 − 800.00 − 0.06. Day 5: 2,999.00 − 1,000.00 − 1.00 − 0.21. The trade: `proceeds`
1,000.00, `amount` 1,000.00, both costs 1.00, `borrow` 0.21, `profit` −2.21. The run: profit
−2.21, costs 2.21, profit with costs doubled −4.42.

**The cut-off.** `uses_the_future` first runs today's check, unchanged. If that finds nothing,
then for each of the same days `d` it works the decisions out again on the days up to `d` only
(the strategy is handed `d + 1` days) and compares them with the first `d + 1` days of the
decisions on every day. The first difference, by day, then share, then `buy`, `sell`, `short`,
`cover`, gives the reason:
`used the future: the decision to <kind> <share> on <day> changes when the prices after <day d> are taken away`.
`short` and `cover` take part in both checks when the file has them.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [x] C10.1 **new** — `load` gives `short` and `cover` as `None` for `strategies/bbrsi.py` and
      `tests/strategies/listed.py`, and as the file's two functions for
      `tests/strategies/listed_short.py`, whose `SETTINGS` list its four kinds of decision as
      `listed.py` lists two. A file with `short` and no `cover` is refused with
      `<file> has short and no cover`, and the reverse with `has cover and no short`. Red
      today: a `Strategy` has no `short`, and both files load.
      Test: `ShortFileTest.test_the_two_new_parts` and `ShortFileTest.test_one_without_the_other`
      Plan: P24 "A strategy is one small file"
      Evidence: `ShortFileTest.test_the_two_new_parts` and `ShortFileTest.test_one_without_the_other` (#139), seen red first on `a3691a0`'s code (`'Strategy' object has no attribute 'short'`; `ValueError not raised`).
      broken: load's refusal of a short without a cover → AssertionError: ValueError not raised
      broken: load giving the file's short → AssertionError: None != 'short'
- [x] C10.2 **new** — A `short` that gives 5 days for 6 is refused by `run` with
      `<file>: short gave 5 days for 6`, and a `cover` that gives numbers with
      `<file>: cover gave numbers, not yes or no`. Red today: `run` calls neither, and trades.
      Test: `ShortFileTest.test_a_bad_answer_is_refused`
      Plan: P09 "Every number comes from tested code"
      Evidence: `ShortFileTest.test_a_bad_answer_is_refused` (#139), seen red first on `a3691a0`'s code (`ValueError not raised`: `run` calls neither).
      broken: run asking short → AssertionError: ValueError not raised
- [x] C10.3 **new** — `run` on the six days of the hand trade gives one trade: `side` `short`,
      `decided` 2024-01-02, `sold` 2024-01-03 at 50.00, `shares` 20, `bought` 2024-01-08 at 50.00,
      `proceeds` 1,000.00, `amount` 1,000.00, `cost_sold` 1.00, `cost_bought` 1.00, `borrow` 0.21,
      `profit` −2.21, `at_end` False; and the run's profit −2.21, costs 2.21 and profit with
      costs doubled −4.42. Red today: `run` reads no `short`, so there is no trade.
      Test: `ShortSaleTest.test_the_hand_trade`
      Plan: P58 "small trades are checked by hand, one of them with a short sale still open";
      P32 "2% a year to borrow the share that is sold"
      Evidence: `ShortSaleTest.test_the_hand_trade` (#140), seen red first on `e28e55c`'s code (`0 != 1`: no trade).
      broken: C10.3 no borrowing charged → AssertionError: False is not true : AAA borrow: Decimal('0.00') != Decimal('0.21')
- [x] C10.4 **new** — The same run gives the six values and the six amounts in the market of the
      table. On day 2, with the short sale open, the value is 1,999.00: not 2,999.00, the cash,
      and not 3,999.00, the cash with the shares added. Red today: every value is 2,000.00.
      Test: `ShortSaleTest.test_an_open_short_sale_adds_nothing`
      Plan: P50 "a short sale that is still open adds nothing to the account's value";
      P55 "the money from a short sale was counted as value"
      Evidence: `ShortSaleTest.test_an_open_short_sale_adds_nothing` (#140), seen red first on `e28e55c`'s code (every value 2000.00).
      broken: C10.4 an open short sale valued as cash plus the shares → AssertionError: False is not true : [Decimal('2000.00'), Decimal('3999.00'), Decimal('3798.94'), Decimal('3878.87'), Decimal('1997.79'), Decimal('1997.79')] != [Decimal('2000.00'), Decimal('1999.00'), Decimal('2198.94'), Decimal('2118.87'), Decimal('1997.79'), Decimal('1997.79')]
- [x] C10.5 **new** — With `AAA` at 50.00 on the first five days and 55.00 on the sixth, and a
      short sale decided on day 4: one trade, `at_end` True, `amount` 1,100.00, `cost_bought`
      1.10, `borrow` 0.09, `profit` −102.19, and the values 1,999.00 on day 5 and 1,897.81 on
      day 6: a loss that is still open on the last day is in the profit. On the same prices, a
      short sale of `AAA` decided on day 5 and one of `BBB` decided on day 4 give exactly one
      trade, `BBB`'s, `side` `short`: the one decided on day 5 trades nothing. Red today: no
      trade, and a profit of 0.
      Test: `ShortSaleTest.test_open_at_the_end` and `ShortSaleTest.test_too_late_to_open`
      Plan: P58 "small trades are checked by hand, one of them with a short sale still open"
      Evidence: `ShortSaleTest.test_open_at_the_end` and `ShortSaleTest.test_too_late_to_open` (#140), seen red first on `e28e55c`'s code (`0 != 1`: no trade).
      broken: C10.5 a short sale open at the end is dropped → AssertionError: 0 != 1
      broken: C10.5 a short sale decided on the last day but one is traded → AssertionError: 2 != 1
- [x] C10.6 **new** — On the hand trade's prices: a `sell` decision on day 2 leaves the short
      sale open (the value of day 3 stays 2,198.94), and a `buy` decision on day 2 opens
      nothing; with `AAA` bought on the decision of day 1, a `cover` decision on day 2 sells
      nothing and a `short` decision on day 2 opens nothing, and its one trade reads `side`
      `long` and `borrow` 0.00; with `buy` and `short` both on day 1, `AAA` is bought, `side`
      `long`; with `AAA` sold short on the decision of day 1, `cover` and `buy` both on day 3
      buy it back on day 4 and open nothing that day: one trade, `side` `short`. Red today:
      `run` reads no `short`, and a trade has no `side`.
      Test: `ShortSaleTest.test_one_open_trade_a_share` and `ShortSaleTest.test_the_other_side_closes_nothing`
      Plan: P58 "small trades are checked by hand"
      Evidence: `ShortSaleTest.test_one_open_trade_a_share` and `ShortSaleTest.test_the_other_side_closes_nothing` (#140), seen red first on `e28e55c`'s code (day 3's value; a trade with no field `side`).
      broken: C10.6 a short sale closed by a sell → AssertionError: False is not true : Decimal('2198.14') != Decimal('2198.94')
      broken: C10.6 a second trade opened on an open share → AssertionError: False is not true : AAA side: 'long' != 'short'
- [x] C10.7 **hold** — Day 2's hand trades stay as they are: `tests/test_tester.py` passes
      unedited, the eight days' profit 39.42 and costs 6.05 among them. To break: in
      `app/tester.py`, on Track B's branch, in its PR, charge the borrowing on a share that is held as
      well; `HandTradesTest` fails, its values day by day first, then the profit 39.42.
      Plan: P25 "adding one does not change the tester"
      Evidence: `tests/test_tester.py` passes, unedited since the spec merged (`git diff --stat 942bc63 main -- tests/test_tester.py` prints nothing), in the Verify run on this branch; broken in #140. Departure: the break fails `test_values_day_by_day` on its values, and that test never reaches the profit; on the whole `HandTradesTest` 5 of its 6 tests fail (#140).
      broken: C10.7 the borrowing charged on a share that is held → AssertionError: False is not true : [Decimal('2000.00'), Decimal('1999.00'), Decimal('2033.08'), Decimal('2095.06'), Decimal('2094.06'), Decimal('2125.59'), Decimal('1973.82'), Decimal('2038.93')] != [Decimal('2000.00'), Decimal('1999.00'), Decimal('2033.16'), Decimal('2095.23'), Decimal('2094.23'), Decimal('2125.84'), Decimal('1974.23'), Decimal('2039.42')]
- [x] C10.8 **new** — `result.to_dict()` gives every trade `side` and `borrow`, the borrowing
      as a text with two decimals; for Day 2's eight days each trade reads `long` and `0.00`
      and the profit is still `"39.42"`; for the hand trade the record, written as JSON and read
      again, equals itself and its trade reads `short` and `0.21`. Red today: a trade's record
      has no `side`.
      Test: `ShortSaleTest.test_the_record`
      Plan: P01 "and is recorded"
      Evidence: `ShortSaleTest.test_the_record` (#140), seen red first on `e28e55c`'s code (`'side' not found`).
      broken: C10.8 the record's side always long → AssertionError: False is not true : 'long' != 'short'
- [x] C10.9 **hold** — `uses_the_future` gives `None` for `strategies/bbrsi.py`,
      `tests/strategies/listed.py` and `tests/strategies/honest_gap.py` (for each pair of
      neighbours in the share order, it buys the first when the gap of their logarithms is more
      than 2 deviations under its average of the last 60 days, today included) on
      `invent(seed, "random")`, seeds 1 to 3. True today; Track 0 adds the file and the test.
      To break, on Track C's branch, in its PR: compare the cut-off's decisions with those of one day
      later (`base[1 : d + 2]`); an honest strategy is then refused.
      Test: `CutOffTest.test_honest_strategies_pass`
      Plan: P29 "If a decision made on or before that day changes too, the idea used the future and is refused."
      Evidence: `CutOffTest.test_honest_strategies_pass` (#136), green on `main` before the cut-off and after it (#147), in the Verify run on this branch; broken on today's check in #136 and on the cut-off in #147.
      broken: honest_gap also buying a share whose next close is half as much again → AssertionError: 'used the future: the decision to buy S01 on 2016-02-15 changes when later prices are doubled' is not None
      broken: C10.9 the cut-off compared with the decisions of one day later → AssertionError: 'used the future: the decision to sell S01 on 2016-03-24 changes when the prices after 2017-08-23 are taken away' is not None
- [x] C10.10 **hold** — Today's check still gives the reason first: for
      `planted/tomorrow.py` on seed 1, C03.1's line whole, ending `changes when later prices are
      doubled`; `tests/test_future.py`, `tests/test_planted.py` and the four tests that compare
      that line whole (two in `tests/test_final.py`, one each in `tests/test_ideas.py` and `tests/test_tester.py`)
      pass unedited. The other two planted cheats are checked by the prefix
      `used the future: ` only, as today, and are not claimed here. To break,
      on Track C's branch, in its PR: run the cut-off before today's check; the reason then ends
      `are taken away`.
      Plan: P05 "Refused, with the reason"
      Evidence: `tests/test_future.py`, `tests/test_planted.py`, `tests/test_final.py`, `tests/test_ideas.py` and `tests/test_tester.py` pass unedited (`git diff --stat 942bc63 main` on the five prints nothing), in the Verify run on this branch; broken in #147. The last two lines replace Day 3's C03.3 and C03.1 breaks, whose finds #147 removed (D10.46).
      broken: C10.10 the cut-off run before today's check → AssertionError: 'used the future: the decision to sell S01 on 2016-02-15 changes when the prices after 2016-02-15 are taken away' != 'used the future: the decision to buy S01 on 2016-02-15 changes when later prices are doubled'
      broken: C10.10 the latest differing day is named → AssertionError: 'used the future: the decision to buy S18 on 2016-02-15 changes when later prices are doubled' != 'used the future: the decision to buy S03 on 2016-01-04 changes when later prices are doubled'
      broken: C10.10 sell before buy → AssertionError: 'used the future: the decision to sell S01 on 2016-02-15 changes when later prices are doubled' != 'used the future: the decision to buy S01 on 2016-02-15 changes when later prices are doubled'
- [x] C10.11 **new** — Three strategy files that today's check lets through are refused on
      `invent(seed, "random")`, seeds 1 to 3, each with a reason that starts
      `used the future: the decision to ` and ends ` are taken away`:
      `tests/strategies/whole_history_gap.py` (as `honest_gap.py`, with the average and
      deviation of every day), `tests/strategies/gap_ahead.py` (the gap read 5 days ahead) and
      `tests/strategies/best_tomorrow.py` (it buys the five shares with the best change
      tomorrow). Red today: `uses_the_future` gives `None` for each, on every seed.
      Test: `CutOffTest.test_three_cheats_that_compare_shares`
      Plan: P57 "It runs the test again on cut-off prices and compares";
      P29 "Run the test again with every price after a day changed"
      Evidence: `CutOffTest.test_three_cheats_that_compare_shares` (#147), seen red first on `8341e29`'s code (`unexpectedly None`, 9 subtests).
      broken: C10.11 the cut-off finds nothing → AssertionError: unexpectedly None : tests/strategies/best_tomorrow.py passes on seed 3
- [x] C10.12 **new** — A strategy written in the test that buys every share on the day whose
      number is half the number of days, and reads no price, is refused with a reason ending
      ` are taken away`. Red today: `None`, as multiplying a price changes nothing it reads.
      Test: `CutOffTest.test_the_number_of_days_is_the_future_too`
      Plan: P57 "It runs the test again on cut-off prices and compares"
      Evidence: `CutOffTest.test_the_number_of_days_is_the_future_too` (#147), seen red first on `8341e29`'s code (`unexpectedly None`).
      broken: C10.12 the cut-off finds nothing → AssertionError: unexpectedly None : half_the_days passes on seed 1
- [x] C10.13 **new** — A strategy whose `buy` and `sell` are honest and whose `short` reads the
      next day's close is refused with a reason naming `the decision to short`; one whose
      `cover` does, with `the decision to cover`. Red today: `uses_the_future` reads `buy` and
      `sell` only, and gives `None`.
      Test: `CutOffTest.test_short_and_cover_are_checked`
      Plan: P29 "If a decision made on or before that day changes too, the idea used the future and is refused."
      Evidence: `CutOffTest.test_short_and_cover_are_checked` (#147), seen red first on `8341e29`'s code (`unexpectedly None`, 4 subtests: two caught by today's check, two only by the cut-off, D10.45).
      broken: C10.13 today's check reads buy and sell only → AssertionError: False is not true : used the future: the decision to cover S01 on 2016-02-15 changes when the prices after 2016-02-15 are taken away
      broken: C10.13 the cut-off reads buy and sell only → AssertionError: unexpectedly None : cover, cut off: a decision on a later day passes

## Verify
```bash
python -m unittest tests.test_short_sale tests.test_cut_off tests.test_tester tests.test_future tests.test_strategy tests.test_planted tests.test_final tests.test_ideas
```

## Notes
- Written on 31 Dec 2026 with Days 9 and 11 to 13; read against the code by the plan-auditor
  (Phase 5) and the spec-auditor at the start of the Day, 31 Dec 2026, and changed in this Day's
  spec-change PR (D10.4 to D10.20; D10.14 to D10.19 are the recheck's findings on this PR's own fixes).
- Picks up H02.1: selling a share that is not owned, the 2% a year, and a hand trade whose short
  sale is still open.
- **Decided here, not in `plan.md`:** 2% a year is charged as 0.02 ÷ 252 of the short sale's
  value at each close, as `checks/pass_mark.py` charged it; the borrowing is rounded once, when
  it is paid or shown, not each day (a day's charge on 1,000 is 0.08, and rounding 0.0794 up
  each day would add a twentieth); `amount` and `proceeds` keep one meaning for both sides.
- **Why the cut-off is added and today's check stays.** The reasons of today's check are in
  force (C03.1, C03.4), and nothing is replaced by adding. The note's table, on fourteen
  strategies and three seeds, has the cut-off refuse everything today's check refuses; that is
  three seeds and one kind of prices, so taking today's check out is not decided here (H10.2).
- The table in [`notes/what-the-old-repositories-give.md`](../notes/what-the-old-repositories-give.md)
  ("The future check, tested") was made with scratch files that are gone. C10.9's and C10.11's
  strategy files are written again by their tracks, and C10.11 is seen red first.
- The notebooks' mistakes this Day's hand trades show: a short sale closed by selling again
  (C10.6), an open short valued as cash plus the shares (C10.4), a trade still open at the end
  dropped (C10.5). "Profit with the wrong sign" is C10.3's −2.21 and C10.5's −102.19.
- **Assumed** — nothing of `gh`, `git` or the system beyond what Days 1 to 8 use.
- **Hand-off** H10.1 → Day 10's spec-auditor: what reading did not settle. `tests/test_tester.py` compares the keys of a trade's record with
  `Trade._fields`, so both gain the same two names (C10.8); whether Day 5's fingerprint or
  record reads a field this Day moves; how long `uses_the_future` takes with the nine cut-off
  runs added (H03.3 measured 3.5 s for BBRSI), since `try_older` runs it on every first try
  and Day 6's 300 runs with it; `listed.py` numbers days from 1, as taken here.
- **Hand-off** H10.2 → the maintainer, after Day 12: whether today's check comes out of
  `app/future.py` once the planted cheats of pairs and trend have run through both.
  **Settled** by the maintainer on 1 Jan 2027, after the Day closed: both checks stay. That the
  cut-off refuses all that the doubling check of Day 3 refuses rests on fourteen strategies and three seeds.
- **Hand-off** H10.3 → Day 11: a strategy that sells short is judged how; the page's tables
  show `above_holding` for every idea today.
- **Hand-off** H10.4 → the maintainer, before BBRSI's final test (H11.6), from the architecture-auditor at the end of Phase 2: a rare
  cheat passes the future check. `_days_checked` (`app/future.py`) takes day 31, every 397th day after it
  and the last day but one, and this Day keeps those days. The auditor's cheat buys after a sharp fall
  only if the day after tomorrow rises; at three thresholds it got the verdict `pass` in 21, 15 and 8
  of the 100 worthless price sets (seeds 1000 to 1099), and 19, 9 and 4 of those got through a cut-off
  on the same days too. `plan.md` promises "Refused". To settle: check the days on which the strategy
  decides to trade as well, what that costs in time (H10.1), and a planted cheat that acts rarely.
  Day 10's spec-auditor measured the cost and this Day does not take it: BBRSI decides on 2,237
  of 2,869 days and one `_decide` takes 0.053 s, so every deciding day, with the cut-off, is about 6 minutes a
  check, times Day 6's 300 runs; the about 231 days that open a trade are about 37 s a check.
  Until it is settled, `Refused` holds for a cheat that acts on one of the nine days checked,
  not for one that acts rarely: a known limit, which no criterion of this Day claims.
- **Hand-off** H10.5 → the maintainer, before BBRSI's final test (H11.6), from the same report: `try_older` and `lock` run the future
  check on the older prices only (`app/ideas.py`), and `final` never runs it, so a strategy that cheats
  only on the newer prices is not refused. Whether a refusal there uses up the one opening of the
  newer prices is the maintainer's to decide: record it, do not choose it. It is decided before
  BBRSI's final test, which H11.6 lets run from 1 Jan 2027: once that test has opened the newer
  prices without the check, adding the check to `final` comes too late for BBRSI.
- **Hand-off** H10.6 → the maintainer, a plan change: `plan.md` says a strategy is one small file
  "with three parts" (P24, which C10.1 serves); with `short` and `cover` it may have five.
  It blocks no track: the wording of `plan.md` is decided at the stop after Day 13 (#130).
- **Defect** D10.1 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 10 · catchable: spec-change PR · nothing said where `short` and `cover` stand in a `Strategy` or that they
  have defaults; `tests/test_future.py`, which C10.10 keeps unedited, builds one from six values.
- **Defect** D10.2 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 10 · catchable: spec-change PR · H10.1 asked whether a Day 2 test compares a trade's keys whole; one does,
  against `Trade._fields`.
- **Defect** D10.3 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 10 · catchable: spec-change PR · C10.9's break compared `d + 2` days with `d + 1`: numpy raises on the two
  shapes, so the test would fail by an error and not refuse an honest strategy.
- **Defect** D10.4 — found: auditor · at: audit · cause: spec · made: Day 10 · catchable: auditor · C10.6's `test_the_other_side_closes_nothing` was
  green whole on `main`: a `run` that reads no `short` or `cover` already sells nothing on `cover`,
  opens nothing on `short` and buys on `buy` with `short`; it now checks `side` and `borrow` too.
- **Defect** D10.5 — found: auditor · at: audit · cause: spec · made: Day 10 · catchable: auditor · C10.5's `test_too_late_to_open` was green whole on
  `main`: no short trades anywhere today; it now has a short of `BBB` that does trade.
- **Defect** D10.6 — found: auditor · at: audit · cause: spec · made: Day 10 · catchable: auditor · H10.4 and H10.5 were addressed to this Day's
  spec-auditor, which only reports, and taken by no criterion; both now go to the maintainer, before BBRSI's final test.
- **Defect** D10.7 — found: auditor · at: audit · cause: spec · made: Day 10 · catchable: auditor · the breaks of Track 0's three holds need code of
  Tracks B and C, and no track ran them; C10.7's break named the profit, while the values fail first.
- **Defect** D10.8 — found: auditor · at: audit · cause: spec · made: Day 10 · catchable: auditor · C10.10 claimed all three planted cheats keep their
  reasons, but only `tomorrow.py`'s is compared whole; three more tests compare C03.1's line whole.
- **Defect** D10.9 — found: auditor · at: audit · cause: spec · made: Day 10 · catchable: auditor · no criterion tried "a share whose trade closed that
  day opens none that day" for a short sale, which Day 11 leans on; C10.6 now does.
- **Defect** D10.10 — found: auditor · at: audit · cause: spec · made: Day 10 · catchable: auditor · C10.6's `Plan:` line named P55, the pairs
  mistake, which it does not check; now P58.
- **Defect** D10.11 — found: auditor · at: audit · cause: spec · made: Day 10 · catchable: auditor · the half-file refusals had a colon that `load`'s
  refusals do not; the spec now picks `load`'s form on purpose. C10.1's P24 quotes "three parts" (H10.6).
- **Defect** D10.12 — found: auditor · at: audit · cause: spec · made: Day 10 · catchable: auditor · "half as much again" for the cut-off's cost was
  measured at about a fifth (plan-auditor).
- **Defect** D10.13 — found: auditor · at: audit · cause: spec · made: Day 10 · catchable: auditor · H10.5 set no time for the maintainer's decision,
  though BBRSI's final test may run first (H11.6) (plan-auditor).
- **Defect** D10.14 — found: auditor · at: recheck · cause: spec · made: Day 10 · catchable: spec-change PR · H10.4's costs, as this PR first wrote them, counted today's check only; with the cut-off they are about 6 minutes and 37 s.
- **Defect** D10.15 — found: auditor · at: recheck · cause: spec · made: Day 10 · catchable: spec-change PR · the holds' breaks said "once Track B/C has merged" while the table put them in those tracks' PRs; now "on the track's branch, in its PR".
- **Defect** D10.16 — found: auditor · at: recheck · cause: spec · made: Day 10 · catchable: spec-change PR · Verify ran none of the three test files C10.10 now holds; it runs `test_planted`, `test_final` and `test_ideas` too.
- **Defect** D10.17 — found: auditor · at: recheck · cause: spec · made: Day 10 · catchable: spec-change PR · C10.10 said three tests compare C03.1's line whole; there are four, in three files.
- **Defect** D10.18 — found: auditor · at: recheck · cause: spec · made: Day 10 · catchable: spec-change PR · C10.6's P58 quote named a short sale still open at the end, which only C10.5 has; it now quotes "small trades are checked by hand".
- **Defect** D10.19 — found: auditor · at: recheck · cause: spec · made: Day 10 · catchable: spec-change PR · H10.6, as this PR first wrote it, set no time for the maintainer's decision; now the stop after Day 13.
- **Answered in #130** by an agent, for this test run: H10.4 and H10.5 stay open and block no
  track of Days 10 to 13; BBRSI's final test does not run until both are settled. H10.6 blocks
  no track either; the maintainer accepted that on 31 Dec 2026.
- **Departure** (P24, H10.6): `plan.md` says a strategy file has three parts. From Track A it may
  have five: `short` and `cover` are optional, for ideas that sell short, and the three parts stay
  required. `plan.md` is not edited here.
- **Defect** D10.20 — found: driver reviewer · at: spec-change PR · cause: process · made: Day 10 · catchable: spec-change PR · the answer to #130 changed H10.6 in the spec, and nothing brought this PR's description along: it still said "Departure: none" and that H10.6 is decided before Track A merges.
- **Defect** D10.21 — found: track-reviewer · at: Track 0 brief · cause: process · made: Day 10 · catchable: track-reviewer · Track 0's brief ran `test_tester`, `test_future` and `test_strategy` only, none of the three files C10.10 also holds (`test_planted`, `test_final`, `test_ideas`): D10.16's gap, made again in the brief.
- **Defect** D10.22 — found: track-reviewer · at: Track 0 brief · cause: process · made: Day 10 · catchable: track-reviewer · Track 0's brief said "all False" for `honest_gap`'s decisions without `dtype=bool`; a float array is refused by the tester ("gave numbers, not yes or no") and the test would have errored instead of testing.
- **Defect** D10.23 — found: track-reviewer · at: Track 0 brief · cause: process · made: Day 10 · catchable: track-reviewer · Track 0's brief had the test call `np.asarray` with no `import numpy as np` in its import list.
- **The answer to the question in #141** (an agent's, for this test run): No promise changes. C10.3–C10.6 and C13.3 agree: sold is the day a short sale opens, bought the day it is bought back. Day 10 puts a short sale's marks out of scope; Day 13 Track A repairs _marks in app/chart.py by reading side, and C13.3's "Red today" already expects the swapped marks. Leave app/chart.py and app/tester.py as they are here. Known limit until then: a short sale's entry and exit marks are drawn swapped.
- **Defect** D10.24 — found: track-reviewer · at: Track A brief · cause: process · made: Day 10 · catchable: track-reviewer · Track A's brief named four functions for `listed_short.py` and not its `indicators` or `import numpy as np`: copied as written, `load` would have refused it with `has no indicators`, after seen red, where `main` could not show it.
- **Defect** D10.25 — found: track-reviewer · at: Track A brief · cause: process · made: Day 10 · catchable: track-reviewer · Track A's brief gave one `--expect` regex for three tests: `seen-red.py` passes if any one matches, so two tests could have been red for another reason unseen; the brief now asks for each test's failure line.
- **Defect** D10.26 — found: track-reviewer · at: Track A brief · cause: process · made: Day 10 · catchable: track-reviewer · Track A's brief gave the six-day closes one share at a time, not one row per day: transposed, every test would fail with `buy gave 2 days for 6`, before and after the change.
- **Defect** D10.27 — found: track-reviewer · at: Track A brief · cause: process · made: Day 10 · catchable: track-reviewer · Track A's brief ran five test files, not the spec's Verify's eight (`test_planted`, `test_final`, `test_ideas` left out): D10.21's gap, made again.
- **Defect** D10.28 — found: track-reviewer · at: Track A brief · cause: process · made: Day 10 · catchable: track-reviewer · Track A's brief said the hand trade's share is "bought back on day 4"; it is bought back on day 5, on day 4's decision.
- **Defect** D10.29 — found: review · at: Track A diff · cause: implementation · made: Day 10 · catchable: track-reviewer · The implementer's `load` gave `namespace.get("short")`, so a file that only assigned a variable named `short` handed that value to `run`; it now gives the file's `short` only when it defines one.
- **Defect** D10.30 — found: track-reviewer · at: Track A diff · cause: process · made: Day 10 · catchable: track-reviewer · This PR's draft said `buy` and `sell` share the gap of a file that only assigns `short`, and that such a variable is never handed to `run`: both false (`buy` alone is refused; a rebound `short = 3` after its `def` is handed over).
- **Defect** D10.31 — found: track-reviewer · at: Track A diff · cause: process · made: Day 10 · catchable: track-reviewer · `test_a_bad_answer_is_refused` loaded its files outside `assertRaises`, so a break of `load`'s new check would have reported the temporary directory's absolute path, which `break.py` refuses; `load` now runs inside it.
- **Defect** D10.32 — found: review · at: Track A diff · cause: process · made: Day 10 · catchable: review · `test_the_two_new_parts` read `strategy.short.__name__`, so a break that gave `None` reported only `FAILED (errors=1)`; it now compares the name and reports `None != 'short'`.
- **Defect** D10.33 — found: track-reviewer · at: Track B brief · cause: process · made: Day 10 · catchable: track-reviewer · Track B's brief ran seen-red with `--expect "AssertionError"`, which one failure alone satisfies; it now expects `FAILED (failures=7)`.
- **Defect** D10.34 — found: track-reviewer · at: Track B brief · cause: spec · made: Day 10 · catchable: auditor · C10.7's break says `HandTradesTest` fails "its values day by day first, then the profit 39.42"; `test_values_day_by_day` stops at the values, and the 39.42 is never reached under the break.
- **Defect** D10.35 — found: track-reviewer · at: Track B brief · cause: process · made: Day 10 · catchable: track-reviewer · Track B's brief named no reader of a short trade's record: the drawing marks the entry at `bought` and the exit at `sold`, and the trades table shows them with no side (H10.7).
- **Defect** D10.36 — found: track-reviewer · at: Track B brief · cause: process · made: Day 10 · catchable: track-reviewer · Track B's brief asked for one `held.side == "short"` in the file, which C10.7's break needs, with no check of it; it now gives `grep -c`, which prints 1.
- **Defect** D10.37 — found: track-reviewer · at: Track B diff · cause: implementation · made: Day 10 · catchable: track-reviewer · `run`'s `borrow_rate` was a branch no test saw: fixing the rate at 0.02 failed nothing; `test_the_hand_trade` now runs at 0 too (borrow 0.00, profit −2.00).
- **Defect** D10.38 — found: track-reviewer · at: Track B diff · cause: process · made: Day 10 · catchable: track-reviewer · This PR's draft said Track A's break "run asking short" was re-recorded before it was; it is now.
- **Defect** D10.39 — found: review · at: Track B diff · cause: process · made: Day 10 · catchable: track-reviewer · Rewriting the tester left ten earlier breaks' finds absent (nine of Day 2, Track A's one), which neither brief nor implementer named; retired and re-recorded here.
- **Defect** D10.40 — found: driver reviewer · at: Track B PR · cause: spec · made: Day 10 · catchable: auditor · The Day 10 spec lets the tester trade a short sale from Track B while the drawing marks it reversed until Day 13 (C13.3): a window in which a drawing is wrong, which no criterion or hand-off names as accepted.
- **Defect** D10.41 — found: track-reviewer · at: Track C brief · cause: process · made: Day 10 · catchable: track-reviewer · The brief's one-line `return` joining the two checks was 112 characters; `ruff format` would have split it, and C10.10's one-line break with it. Now `check = (...)` and `return _later_prices_changed(*check) or _cut_off(*check)`.
- **Defect** D10.42 — found: track-reviewer · at: Track C brief · cause: process · made: Day 10 · catchable: track-reviewer · The brief asked seen-red for "all three red" but `seen-red.py` only searches the output; it now also asks for `FAILED (failures=12)` with no errors (14 once D10.45 added two cases).
- **Defect** D10.43 — found: track-reviewer · at: Track C brief · cause: process · made: Day 10 · catchable: track-reviewer · The brief left today's check's slicing unwritten, so copying the cut-off's `whole[: d + 1]` would have made C10.9's break find two places; it now names `a[: d + 1]`.
- **Defect** D10.44 — found: track-reviewer · at: Track C brief · cause: process · made: Day 10 · catchable: track-reviewer · The brief named a new `KINDS` in `app/future.py`, a name `app/ideas.py` and `app/prices.py` already use with other meanings; now `DECISIONS`.
- **Defect** D10.45 — found: track-reviewer · at: Track C diff · cause: process · made: Day 10 · catchable: track-reviewer · C10.13's two strategies were caught by today's check, so no test saw the cut-off read `short` and `cover`: comparing `buy` and `sell` only in the cut-off failed nothing. Two cases that only the cut-off sees were added, each with its ending checked.
- **Defect** D10.46 — found: track-reviewer · at: Track C diff · cause: process · made: Day 10 · catchable: track-reviewer · The rewrite of `app/future.py` removed the finds of two Day 3 breaks (C03.3, C03.1 sell before buy), which neither the brief nor the implementer named; retired, pinned at 8341e29, and recorded again.
- **Defect** D10.47 — found: CI · at: Track C PR · cause: process · made: Day 10 · catchable: review · Day 3's break "C03.1 the last day but one is not checked" is still caught, but with the cut-off it now fails on the cut-off's reason instead of `None`; the recorded report differed and "A track's breaks replay" failed. Only this track's own breaks and the two retired ones were run locally, not the earlier Days' breaks on `app/future.py`. CI's Linux report taken with `break.py --take-reports`. The first fix took it into `specs/breaks/day-03.json` only; the replay also reads the closed Day's `broken:` line in `specs/day-03-future-and-download.md`, which is now changed to the same report, so the check failed a second time.
- **Closed** on 1 Jan 2027 on `e4d2bb1`: 13 of 13 criteria ticked, 10 `new` and 3 `hold`
  (`break-lines.py --spec` read 0 of 0 before, 20 of 20 now). The tracks' Defect lines D10.24 to
  D10.47 were in their PR bodies only (#139, #140, #147) and are carried here unchanged. The
  Verify block ran `Ran 80 tests in 617.093s`, `OK`, and `git diff --stat 942bc63 main` on the five test files C10.7 and
  C10.10 hold unedited printed nothing.
- **Departures:** C10.7's break fails `test_values_day_by_day` on the values, and that test never
  reaches the profit 39.42 the criterion names; run on the whole `HandTradesTest`, 5 of its 6
  tests fail (#140, D10.34). C10.13's test checks each reason's ending too, stricter than the
  criterion, so that each check's reading of `short` and `cover` has a break (#147, D10.45).
  H10.6 (five parts where `plan.md` says three) stays the maintainer's, at the stop after Day 13.
- **H10.1, answered by the tracks:** `tests.test_cut_off` takes 18 s and the Verify block's files
  504 s together with the cut-off added (#147). A short sale's marks are drawn swapped until Day 13 (#141).
- **A merge by hand:** #140 was merged on the maintainer's word (8341e29) over the reviewer's one blocker,
  those swapped marks, accepted until Day 13 (C13.3; park #145). Added after the close, which left it out.
- **Not a phase's last close:** Phase 5 runs to Day 13, so no blind relabel here.
