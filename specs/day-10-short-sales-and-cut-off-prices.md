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
  checks together cost half as much again as today's alone — H10.2.

## Tracks

| Track | Owner | Work |
|---|---|---|
| 0 | | the tests that pass before and after: C10.7, C10.9, C10.10 |
| A | | `short` and `cover` in a strategy file: C10.1, C10.2 |
| B | | the short sale in the tester: C10.3–C10.6, C10.8 |
| C | | the cut-off: C10.11–C10.13 |

## The rules, exactly

**The file.** A strategy file may define `short(close, ind, settings)` and
`cover(close, ind, settings)`, each giving True or False for every day and share, as `buy` and
`sell` do. `load` gives a `Strategy` with the two new fields `short` and `cover`, after `chart` and
`None` when not given, so that a `Strategy` built from six values still is one; both are `None`
for a file that has neither. A file with one and not the other is refused:
`<file>: has short and no cover`, or `<file>: has cover and no short`.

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
- [ ] C10.1 **new** — `load` gives `short` and `cover` as `None` for `strategies/bbrsi.py` and
      `tests/strategies/listed.py`, and as the file's two functions for
      `tests/strategies/listed_short.py`, whose `SETTINGS` list its four kinds of decision as
      `listed.py` lists two. A file with `short` and no `cover` is refused with
      `<file>: has short and no cover`, and the reverse with `has cover and no short`. Red
      today: a `Strategy` has no `short`, and both files load.
      Test: `ShortFileTest.test_the_two_new_parts` and `ShortFileTest.test_one_without_the_other`
      Plan: P24 "A strategy is one small file"
- [ ] C10.2 **new** — A `short` that gives 5 days for 6 is refused by `run` with
      `<file>: short gave 5 days for 6`, and a `cover` that gives numbers with
      `<file>: cover gave numbers, not yes or no`. Red today: `run` calls neither, and trades.
      Test: `ShortFileTest.test_a_bad_answer_is_refused`
      Plan: P09 "Every number comes from tested code"
- [ ] C10.3 **new** — `run` on the six days of the hand trade gives one trade: `side` `short`,
      `decided` 2024-01-02, `sold` 2024-01-03 at 50.00, `shares` 20, `bought` 2024-01-08 at 50.00,
      `proceeds` 1,000.00, `amount` 1,000.00, `cost_sold` 1.00, `cost_bought` 1.00, `borrow` 0.21,
      `profit` −2.21, `at_end` False; and the run's profit −2.21, costs 2.21 and profit with
      costs doubled −4.42. Red today: `run` reads no `short`, so there is no trade.
      Test: `ShortSaleTest.test_the_hand_trade`
      Plan: P58 "small trades are checked by hand, one of them with a short sale still open";
      P32 "2% a year to borrow the share that is sold"
- [ ] C10.4 **new** — The same run gives the six values and the six amounts in the market of the
      table. On day 2, with the short sale open, the value is 1,999.00: not 2,999.00, the cash,
      and not 3,999.00, the cash with the shares added. Red today: every value is 2,000.00.
      Test: `ShortSaleTest.test_an_open_short_sale_adds_nothing`
      Plan: P50 "a short sale that is still open adds nothing to the account's value";
      P55 "the money from a short sale was counted as value"
- [ ] C10.5 **new** — With `AAA` at 50.00 on the first five days and 55.00 on the sixth, and a
      short sale decided on day 4: one trade, `at_end` True, `amount` 1,100.00, `cost_bought`
      1.10, `borrow` 0.09, `profit` −102.19, and the values 1,999.00 on day 5 and 1,897.81 on
      day 6: a loss that is still open on the last day is in the profit. A short sale decided on
      day 5 trades nothing. Red today: no trade, and a profit of 0.
      Test: `ShortSaleTest.test_open_at_the_end` and `ShortSaleTest.test_too_late_to_open`
      Plan: P58 "small trades are checked by hand, one of them with a short sale still open"
- [ ] C10.6 **new** — On the hand trade's prices: a `sell` decision on day 2 leaves the short
      sale open (the value of day 3 stays 2,198.94), and a `buy` decision on day 2 opens
      nothing; with `AAA` bought on the decision of day 1, a `cover` decision on day 2 sells
      nothing and a `short` decision on day 2 opens nothing; with `buy` and `short` both on day
      1, `AAA` is bought. Red today: `run` reads no `short`.
      Test: `ShortSaleTest.test_one_open_trade_a_share` and `ShortSaleTest.test_the_other_side_closes_nothing`
      Plan: P55 "only one of the two shares was traded, and the money from a short sale was counted as value"
- [ ] C10.7 **hold** — Day 2's hand trades stay as they are: `tests/test_tester.py` passes
      unedited, the eight days' profit 39.42 and costs 6.05 among them. To break: in
      `app/tester.py`, charge the borrowing on a share that is held as well;
      `HandTradesTest`'s profit is no longer 39.42.
      Plan: P25 "adding one does not change the tester"
- [ ] C10.8 **new** — `result.to_dict()` gives every trade `side` and `borrow`, the borrowing
      as a text with two decimals; for Day 2's eight days each trade reads `long` and `0.00`
      and the profit is still `"39.42"`; for the hand trade the record, written as JSON and read
      again, equals itself and its trade reads `short` and `0.21`. Red today: a trade's record
      has no `side`.
      Test: `ShortSaleTest.test_the_record`
      Plan: P01 "and is recorded"
- [ ] C10.9 **hold** — `uses_the_future` gives `None` for `strategies/bbrsi.py`,
      `tests/strategies/listed.py` and `tests/strategies/honest_gap.py` (for each pair of
      neighbours in the share order, it buys the first when the gap of their logarithms is more
      than 2 deviations under its average of the last 60 days, today included) on
      `invent(seed, "random")`, seeds 1 to 3. True today; Track 0 adds the file and the test.
      To break, once Track C has merged: compare the cut-off's decisions with those of one day
      later (`base[1 : d + 2]`); an honest strategy is then refused.
      Test: `CutOffTest.test_honest_strategies_pass`
      Plan: P29 "If a decision made on or before that day changes too, the idea used the future and is refused."
- [ ] C10.10 **hold** — The three planted cheats keep the reasons they have today: for
      `planted/tomorrow.py` on seed 1, C03.1's line, ending `changes when later prices are
      doubled`; `tests/test_future.py` and `tests/test_planted.py` pass unedited. To break,
      once Track C has merged: run the cut-off before today's check; the reason then ends
      `are taken away`.
      Plan: P05 "Refused, with the reason"
- [ ] C10.11 **new** — Three strategy files that today's check lets through are refused on
      `invent(seed, "random")`, seeds 1 to 3, each with a reason that starts
      `used the future: the decision to ` and ends ` are taken away`:
      `tests/strategies/whole_history_gap.py` (as `honest_gap.py`, with the average and
      deviation of every day), `tests/strategies/gap_ahead.py` (the gap read 5 days ahead) and
      `tests/strategies/best_tomorrow.py` (it buys the five shares with the best change
      tomorrow). Red today: `uses_the_future` gives `None` for each, on every seed.
      Test: `CutOffTest.test_three_cheats_that_compare_shares`
      Plan: P57 "It runs the test again on cut-off prices and compares";
      P29 "Run the test again with every price after a day changed"
- [ ] C10.12 **new** — A strategy written in the test that buys every share on the day whose
      number is half the number of days, and reads no price, is refused with a reason ending
      ` are taken away`. Red today: `None`, as multiplying a price changes nothing it reads.
      Test: `CutOffTest.test_the_number_of_days_is_the_future_too`
      Plan: P57 "It runs the test again on cut-off prices and compares"
- [ ] C10.13 **new** — A strategy whose `buy` and `sell` are honest and whose `short` reads the
      next day's close is refused with a reason naming `the decision to short`; one whose
      `cover` does, with `the decision to cover`. Red today: `uses_the_future` reads `buy` and
      `sell` only, and gives `None`.
      Test: `CutOffTest.test_short_and_cover_are_checked`
      Plan: P29 "If a decision made on or before that day changes too, the idea used the future and is refused."

## Verify
```bash
python -m unittest tests.test_short_sale tests.test_cut_off tests.test_tester tests.test_future tests.test_strategy
```

## Notes
- **Provisional.** Written on 31 Dec 2026 with Days 9 and 11 to 13. Not read by the
  spec-auditor: it reads this spec at the start of the Day.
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
- **Hand-off** H10.3 → Day 11: a strategy that sells short is judged how; the page's tables
  show `above_holding` for every idea today.
- **Hand-off** H10.4 → Day 10's spec-auditor, from the architecture-auditor at the end of Phase 2: a rare
  cheat passes the future check. `_days_checked` (`app/future.py`) takes day 31, every 397th day after it
  and the last day but one, and this Day keeps those days. The auditor's cheat buys after a sharp fall
  only if the day after tomorrow rises; at three thresholds it got the verdict `pass` in 21, 15 and 8
  of the 100 worthless price sets (seeds 1000 to 1099), and 19, 9 and 4 of those got through a cut-off
  on the same days too. `plan.md` promises "Refused". To settle: check the days on which the strategy
  decides to trade as well, what that costs in time (H10.1), and a planted cheat that acts rarely.
- **Hand-off** H10.5 → Day 10's spec-auditor, from the same report: `try_older` and `lock` run the future
  check on the older prices only (`app/ideas.py`), and `final` never runs it, so a strategy that cheats
  only on the newer prices is not refused. Whether a refusal there uses up the one opening of the
  newer prices is the maintainer's to decide: record it, do not choose it.
- **Defect** D10.1 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 10 · catchable: spec-change PR · nothing said where `short` and `cover` stand in a `Strategy` or that they
  have defaults; `tests/test_future.py`, which C10.10 keeps unedited, builds one from six values.
- **Defect** D10.2 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 10 · catchable: spec-change PR · H10.1 asked whether a Day 2 test compares a trade's keys whole; one does,
  against `Trade._fields`.
- **Defect** D10.3 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 10 · catchable: spec-change PR · C10.9's break compared `d + 2` days with `d + 1`: numpy raises on the two
  shapes, so the test would fail by an error and not refuse an honest strategy.
