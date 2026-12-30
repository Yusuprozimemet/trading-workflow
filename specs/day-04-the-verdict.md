# Day 04 — The verdict: more than holding, the chance of luck, the pass mark

**Phase:** 1 · **Depends on:** Day 3 · **Expected PRs:** 5

## Goal
The app gives a test one of three verdicts by `plan.md`'s pass mark, counts a dip idea's profit
against holding the same shares, and has tried that pass mark on invented prices: a worthless dip
idea passes in at most 5 of 100 price sets and a good one in at least 95.

## In scope
- `app/verdict.py`: `luck`, `limit`, `holding`, `above_holding`, `verdict`.
- `app/__main__.py`: the command `try-pass-mark dip [--limit <number>]`, `--limit` 0.05 when
  not given. `dip` is its only kind until Phase 5; the parser refuses any other (exit 2).

## Out of scope
- The idea card, tries on older prices, the lock and the count of ideas that opened the newer
  prices — Day 5. This Day's trial runs the final test alone.
- The tuned, cheating and changed ideas — Day 6.
- Pairs and trend ideas: for pairs, profit is not counted against holding — Phase 5.

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | the chance of luck and the three verdicts: C04.1–C04.4 |
| B | | counting against holding: C04.5–C04.7 |
| C | | the pass mark tried on invented prices: C04.8–C04.10 |

## The rules, exactly

**The chance of luck.** `luck(daily)` takes the profit of each day of a test. It is the chance, by
Student's t with one-sided limits and (days − 1) degrees of freedom, of an average this far above
zero when the true average is zero: t = average / (deviation / √days), the deviation divided by
(days − 1). With fewer than two days, or a deviation of zero, it is 1. The app has no `scipy`: the
function is written out and tested against the figures below.

**The limit.** `limit(opened)` is 0.05 halved once for each idea that opened the newer prices
before: 0.05, 0.025, 0.0125, 0.00625.

**Holding.** `holding(prices, days, money, cost_rate)`: `prices` is a set as `app.prices` loads or
invents it, `days` the test's days in order, `money` and `cost_rate` `Decimal`s. Each share of
`prices.shares` gets `money` divided by the number of shares, to the cent (half up, as everywhere
here), bought at the first day's close and sold at the last day's, `cost_rate` of the amount and of
the proceeds a time, each to the cent, as the tester rounds; the shares bought are never rounded.
Holding's value at a day's close is the sum, over the shares, of shares × close, each to the cent.
Its profit of a day is that value minus the day before's; on the first day, minus the money put in
(`each` × the number of shares: 1,714.30 in C04.7, not `money`'s 1,714.29) and the buying costs; on the last, also minus the selling costs (the last day's values are the
proceeds). It returns a `Holding` (a `NamedTuple`): `each` (the money per share), `proceeds`,
`cost_bought` and `cost_sold` (lists in the order of `prices.shares`), `daily` (one profit a day),
`costs` (all four kinds of cost added) and `profit` (the sum of `daily`: the proceeds minus
`each` × the number of shares and the costs).

**More than holding.** `above_holding(result, prices)` takes the `Result` of `app.tester.run` on
`prices` and reads only these fields of it, the ones the record's keys of the same names come from in
`to_dict` (`days[].day` as a date, not the record's text): `amount`,
`cost_rate`, `days[].day`, `days[].value`, `days[].in_market`, `profit` and
`profit_costs_doubled`. `money` is the average of `days[].in_market` over each day of the test but
the last (the money that stays in for the next day), to the cent; 0 for a test of fewer than two days. With no days at all, `above_holding` gives
`money` 0, a `Holding` of zeros with empty lists, an empty `daily`, and `profit` `result.profit`. The idea's profit of a day is its
`value` minus the day before's; on the first day, minus `amount` × the number of shares, the cash it
started with. It returns an `AboveHolding` (a `NamedTuple`): `money`, `holding` (the `Holding` of
`holding(prices, [each day], money, cost_rate)`), `daily` (the idea's profit of each day minus
holding's), `profit` (the sum of `daily`, which is `result.profit` − `holding.profit`) and
`profit_costs_doubled` (`result.profit_costs_doubled` − (`holding.profit` − `holding.costs`)).
For a dip idea these are the verdict's numbers: its profit is `profit`, and its chance of luck is
`luck` of `daily`.

**The verdict.** `verdict(trades, profit, profit_costs_doubled, luck, limit)`:

| Trades | Profit after costs | With costs doubled | Chance of luck | Verdict |
|---:|---|---|---|---|
| under 30 | any | any | any | not enough evidence |
| 30 or more | a loss | any | any | fail |
| 30 or more | exactly zero | any | any | not enough evidence |
| 30 or more | a profit | zero or a loss | any | not enough evidence |
| 30 or more | a profit | a profit | at the limit or over | not enough evidence |
| 30 or more | a profit | a profit | under the limit | pass |

**The trial.** `try-pass-mark dip` gives each of the 200 sets the verdict of the rules above, with
`trades` the number of trades of the run, and prints one line for `worthless` (the `random` sets)
and one for `good` (the `dip` sets). Its average number of trades is rounded to the whole number,
half up: 43.2 prints 43 and 73.6 prints 74. The limit decides only between `pass` and `not enough
evidence`, so `fail` and the average number of trades do not depend on `--limit`. It exits 0 when
the `worthless` line's `pass` is at most 5 and the `good` line's `pass` is at least 95 with an
average of 30 trades or more (the average as printed), and 1 otherwise.

## Holding by hand

Day 2's eight days: the idea had 0, 1,000, 1,000, 0, 1,000, 2,000 and 1,000 in the market at the
close of days 1 to 7, 857.14 on average. Holding puts 428.57 into `AAA` at 20.00 and 428.57 into
`BBB` at 50.00, and sells at 20.50 and 51.30: 439.28 and 439.71. Its costs are 0.43 and 0.43 to
buy, 0.44 and 0.44 to sell: 1.74. Holding's profit is 20.11; the idea's was 39.42. **Above holding:
19.31; with costs doubled 33.37 − 18.37 = 15.00.**

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [x] C04.1 **new** — `luck` gives, to four decimals: 0.0066 for 1, 2, 3, 4, 5; 0.2653 for 3, −1, 4,
      −1, 5, −9, 2, 6; 0.0872 for 0.5, −0.2, 0.1, 0.4, −0.3, 0.2, 0.3, −0.1, 0.2, 0.1. It gives 1
      for one day, for no day, and for five days of the same amount. The same amounts with their
      signs turned give 1 minus the figure. Red today: there is no `app/verdict.py`.
      Test: `LuckTest.test_three_series_by_hand` and `LuckTest.test_no_evidence_is_one`
      Plan: P34 "chance of luck under 5%"
      Evidence: `LuckTest.test_three_series_by_hand` and `LuckTest.test_no_evidence_is_one` (#36), seen red first on `cc2b2cd`'s code.
      broken: C04.1 the deviation divided by days → AssertionError: 0.0045 != 0.0066
      broken: C04.1 the sign of t ignored → AssertionError: 0.0066 != 0.9934
      broken: C04.1 one degree of freedom takes the odd series → AssertionError: 0.0069 != 0.1024
      broken: C04.1 equal amounts compared as floats → AssertionError: 0.0 != 1.0
      broken: C04.1 a float deviation of zero → FAILED (errors=1)
- [x] C04.2 **new** — For 565 days, a series whose t is 1.6476 has a `luck` of 0.0500 and one whose
      t is 1.9642 of 0.0250, to four decimals; a higher average with the same deviation gives a
      smaller figure. Red today: there is no `luck`.
      Test: `LuckTest.test_565_days`
      Plan: P34 "chance of luck under 5%"
      Evidence: `LuckTest.test_565_days` (#36), seen red first on `cc2b2cd`'s code, by the missing `app/verdict.py` that holds `luck` (D04.15).
      broken: C04.2 the even series one term short → AssertionError: 0.0503 != 0.05
- [x] C04.3 **new** — `limit` gives 0.05, 0.025, 0.0125 and 0.00625 for 0, 1, 2 and 3 ideas before.
      Red today: there is no `limit`.
      Test: `LimitTest.test_halves_each_time`
      Plan: P34 "2.5% for the second idea that opens the newer prices"
      Evidence: `LimitTest.test_halves_each_time` (#36), seen red first on `cc2b2cd`'s code, by the missing `app/verdict.py` that holds `limit` (D04.15).
      broken: C04.3 the first limit halved → AssertionError: Lists differ: [0.025, 0.0125, 0.00625, 0.003125] != [0.05, 0.025, 0.0125, 0.00625]
- [x] C04.4 **new** — `verdict` gives the table's six rows, and at the edges: 29 trades with a loss,
      not enough evidence; 30 trades with a loss of one cent, fail; 30 trades and a profit of
      exactly 0, not enough evidence; a chance of luck equal to the limit, not enough evidence. Red
      today: there is no `verdict`.
      Test: `VerdictTest.test_the_six_rows` and `VerdictTest.test_the_edges`
      Plan: P33 "still a profit with costs doubled"; P35 "A loss with 30 or more trades is a fail"
      Evidence: `VerdictTest.test_the_six_rows` and `VerdictTest.test_the_edges` (#36), seen red first on `cc2b2cd`'s code, by the missing `app/verdict.py` that holds `verdict` (D04.15).
      broken: C04.4 luck equal to the limit passes → AssertionError: 'pass' != 'not enough evidence'
      broken: C04.4 30 trades are too few → AssertionError: 'not enough evidence' != 'fail'
      broken: C04.4 a profit of zero fails → AssertionError: 'fail' != 'not enough evidence'
      broken: C04.4 zero with costs doubled passes → AssertionError: 'pass' != 'not enough evidence'
- [x] C04.5 **new** — `holding` on Day 2's eight days with 857.14 gives proceeds of 439.28 and
      439.71, costs of 0.43, 0.43, 0.44 and 0.44, and a profit of 20.11. Red today: there is no `holding`.
      Test: `HoldingTest.test_holding_by_hand`
      Plan: P36 "what holding the same shares would have made"
      Evidence: `HoldingTest.test_holding_by_hand` (#37), seen red first on `b1b3e72`'s code. The breaks of `HoldingTest.test_short_and_late_tests`, which no criterion names (D04.19), are here too: it checks the rules this criterion's figures rest on.
      broken: holding always starting on the set's first row → AssertionError: Lists differ: [Decimal('514.28'), Decimal('407.14')] != [Decimal('397.54'), Decimal('458.03')]
      broken: no case for a test of one day's money in the market → FAILED (errors=1)
      broken: no case for holding over no days → FAILED (errors=1)
      broken: holding's buying costs taken off the last day → AssertionError: Decimal('0.00') != Decimal('-0.86') : day 1
      broken: holding's selling costs on the money put in, not the proceeds → AssertionError: Lists differ: [Decimal('0.43'), Decimal('0.43')] != [Decimal('0.44'), Decimal('0.44')]
- [x] C04.6 **new** — `above_holding` on Day 2's run gives 857.14 as the average in the market,
      19.31 above holding after costs and 15.00 with costs doubled; its eight daily amounts add up
      to 19.31. Red today: there is no `above_holding`.
      Test: `HoldingTest.test_above_holding_by_hand`
      Plan: P36 "with the same amount of money in the market on average"; P41 "counted against holding the same shares"
      Evidence: `HoldingTest.test_above_holding_by_hand` (#37), seen red first on `b1b3e72`'s code.
      broken: holding's costs not doubled in the profit with costs doubled → AssertionError: Decimal('13.26') != Decimal('15.00')
      broken: the idea's first day counted from one share's amount → AssertionError: Decimal('1019.31') != Decimal('19.31')
- [x] C04.7 **new** — On the eight days below, where both shares rise 1% a day, an idea that holds
      both from day 2 to day 8 has a profit of 118.85 and is not above holding: holding gets
      857.15 a share (1,714.29 on average in the market), its profit is 120.04, and
      `above_holding`'s total is −1.19. `AAA`: 20.00, 20.20, 20.40, 20.61, 20.81, 21.02, 21.23,
      21.44. `BBB`: 50.00, 50.50, 51.01, 51.52, 52.03, 52.55, 53.08, 53.61. Red today: there is no
      `above_holding`.
      Test: `HoldingTest.test_a_rising_market_is_no_profit`
      Plan: P41 "Dip and trend ideas are counted against holding the same shares"
      Evidence: `HoldingTest.test_a_rising_market_is_no_profit` (#37), seen red first on `b1b3e72`'s code.
      broken: holding's first day counted from money, not each times the shares → AssertionError: Decimal('120.05') != Decimal('120.04')
      broken: money rounded half even → AssertionError: Decimal('857.14') != Decimal('857.15')
- [x] C04.8 **new** — `python -m app try-pass-mark dip` runs BBRSI's final test, the decisions from
      2024-11-01 on, with the limit 0.05, on the invented `random` sets of seeds 1000 to 1099 and
      the `dip` sets of seeds 5000 to 5099, and prints two lines of the form
      `worthless: pass 3, fail 37, not enough evidence 60 of 100; 43 trades on average`. On the
      `worthless` line `pass` is at most 5. Red today: `app` knows no `try-pass-mark`.
      Test: `TryPassMarkTest.test_worthless_rarely_passes`
      Plan: P37 "the first job of Phase 1 is to try it on invented prices"; P02 "Not a pass, in at least 95 of 100"
      Evidence: `TryPassMarkTest.test_worthless_rarely_passes` (#38), seen red first on `a398e29`'s code. The break of `TryPassMarkTest.test_only_dip`, In scope's refusal of any kind but `dip`, which no criterion names, is here too.
      broken: C04.8 the chance of luck left out of the verdict → AssertionError: 46 not less than or equal to 5
      broken: a kind other than dip accepted → AssertionError: 0 != 2
- [x] C04.9 **new** — On the `good` line of that command `pass` is at least 95, and the average
      number of trades it prints is 30 or more; with both lines at their mark the command exits 0. Red
      today: `app` knows no `try-pass-mark`.
      Test: `TryPassMarkTest.test_good_passes`
      Plan: P04 "Pass, in at least 95 of 100 invented price sets"
      Evidence: `TryPassMarkTest.test_good_passes` (#38), seen red first on `a398e29`'s code.
      broken: C04.9 the good line on worthless prices → AssertionError: 4 not greater than or equal to 95
- [x] C04.10 **new** — On each line the three counts add up to 100. `try-pass-mark dip --limit 1`
      prints the same `fail` count and average number of trades on each line as the run without
      `--limit`, its `worthless` line's `pass` is over 5 (the limit is what holds it back), and it
      exits 1. Red today: `app` knows no `try-pass-mark`.
      Test: `TryPassMarkTest.test_counts_add_up` and `TryPassMarkTest.test_without_the_limit`
      Plan: P34 "chance of luck under 5%"
      Evidence: `TryPassMarkTest.test_counts_add_up` and `TryPassMarkTest.test_without_the_limit` (#38), seen red first on `a398e29`'s code.
      broken: C04.10 the exit code blind to worthless passes → AssertionError: 0 != 1
      broken: C04.10 fail counted for not enough evidence → AssertionError: 77 != 100
      broken: C04.10 --limit ignored → AssertionError: 3 not greater than 5

## Verify
```bash
python -m unittest discover -s tests
python -m app try-pass-mark dip
```

## Notes
- **Tried before this spec, 29 Dec 2026** (`python checks/pass_mark_dip.py`, written from `plan.md`
  before any code of the app; `plan.md` still says "not tried"): on these seeds the final test
  alone gave `worthless: pass 3, fail 37, not enough evidence 60`, 43 trades on average, and
  `good: pass 100`, 74 trades. Without the limit for luck, 46 worthless sets would pass. On 1,000
  sets through older and newer prices: worthless passed 14 times, tuned 9, good 977.
- The app's tester rounds to the cent and the trial did not, so a count may differ by one or two.
  A larger difference means the code and the trial disagree: find which is wrong. Do not move a
  seed or a mark to make a count fit.
- **Stop and ask:** if the worthless line is over 5 or the good line under 95 with code that
  matches the trial, the pass mark for dip ideas does not work as `plan.md` proposes. That is a
  change of `plan.md`, not a patch.
- **How strong the invented effect is:** a fall of 10% in a day, of which three quarters come back
  in 10 days, about once in 60 days a share. A weaker effect was not tried; for pairs, `plan.md`
  found a weak idea missed four times in ten.
- **Decided here, not by `plan.md`:** Student's t on daily amounts, as `checks/pass_mark.py` used
  for pairs; holding buys once and never rebalances; holding pays costs too.
- C04.1's and C04.2's figures were computed with `scipy` on 29 Dec 2026; the hand figures of
  "Holding by hand" with a few lines of `decimal`.
- The 200 price sets take time: the spec-auditor measured 0.15 s a `random` set and 0.22 s a `dip`
  set, about 35 s a run of the command. `TryPassMarkTest` runs it twice, once without `--limit` in
  `setUpClass`, shared by its tests, and once with `--limit 1`: keep it under two minutes, since the
  kit runs every break twice.
- **Defect** D04.1 — found: auditor · at: audit · cause: spec · made: Day 04 · catchable: auditor ·
  C04.10's "with the limit set to 1" named no way to set it; the command now takes `--limit`.
- **Defect** D04.2 — found: auditor · at: audit · cause: spec · made: Day 04 · catchable: auditor ·
  C04.9's "exits 1 otherwise" was checked by no test; C04.10 now asks exit 1 under `--limit 1`.
- **Defect** D04.3 — found: auditor · at: audit · cause: spec · made: Day 04 · catchable: auditor ·
  H02.3 asked this spec to name the record's keys it reads, and it named none, nor what `holding`
  and `above_holding` return, which C04.5–C04.7 check; both are named in "The rules, exactly".
  Found by the plan-auditor and the spec-auditor both.
- **Defect** D04.4 — found: auditor · at: audit · cause: spec · made: Day 04 · catchable: auditor ·
  each side's profit of a day (its first day, holding's rounding, the days its costs fall on) was
  undefined, and C04.6 checks only their sum, while `luck` and C04.8's counts read each day; the
  rule the auditor's stand-in reproduced the trial's counts with is now written out.
- **Defect** D04.5 — found: auditor · at: audit · cause: spec · made: Day 04 · catchable: auditor ·
  the average number of trades had no rounding (43.2 and 73.6); half up to the whole number.
- **Defect** D04.6 — found: auditor · at: audit · cause: spec · made: Day 04 · catchable: auditor ·
  "under a minute" could not hold three runs of the command; C04.10 now reads its run with
  `--limit 1` against the shared one (`fail` and trades do not depend on the limit) instead of a
  third run, and the note gives the measured time.
- **Defect** D04.7 — found: auditor · at: audit · cause: spec · made: Day 04 · catchable: auditor ·
  C04.10's `Plan:` named P33; it shows the limit for luck at work, P34.
- **Defect** D04.8 — found: auditor · at: audit · cause: spec · made: Day 04 · catchable: auditor ·
  the command's `dip` named no other kind; In scope now says it is the only one and others exit 2.
- H02.3 (Day 2) is settled by "More than holding": the fields read are named as `to_dict`'s keys.
- **Defect** D04.9 — found: auditor · at: audit · cause: spec · made: Day 04 · catchable: auditor ·
  found on the recheck: "the money put in" could be read as `money`, which gives C04.7 120.05 and
  −1.20 (`each` × 2 is 1,714.30); no rule said when the command exits 1 once that left C04.9; a
  test of one day divided `money` by zero. Each is now said. The second recheck: a test of no
  days gave `holding` no first close, and "30 trades on average" did not say rounded or not.
- **Hand-off** H04.1 → Day 5's spec-auditor (from the plan-auditor on Phase 1): C05.19 prints a new
  line after `test` on a folder with no `invented.txt`, which changes C02.13's exact output
  (`tests/test_tester.py`) with no `Replaces:` line.
- **Hand-off** H04.2 → Day 5's and Day 6's spec-auditors (from the plan-auditor): nothing says
  whether a try or a final runs on the card's `shares` only, or what a folder missing one of them
  does; Day 6 does not say which shares the planted ideas' cards carry (`S01`–`S20`).
- **Hand-off** H04.3 → Track C's brief: `main()` in `app/__main__.py` is 46 lines and the limit is
  60; add `try-pass-mark` through a helper, as `_add_download` is.
- **Hand-off** H04.4 → the maintainer, at Day 4's close: `plan.md`'s lines on the dip pass mark and
  the tuned idea still say "not tried", and its list of things to try still has the hour on
  ready-made testers, which Day 3 recorded as dropped. Status lines, not commitments: reword them
  at the stop after Phase 2.
- **Defect** D04.10 — found: track-reviewer · at: Track A brief · cause: process · made: Day 04 ·
  catchable: track-reviewer · same-as: D01.19 · Track A's brief imported `app.verdict` at the top
  of the test module, which CI's "Track tests seen red" refuses; each test now imports it.
- **Defect** D04.11 — found: track-reviewer · at: Track A brief · cause: process · made: Day 04 ·
  catchable: track-reviewer · the brief's case for a deviation of zero, five floats `0.1`, has a
  deviation of exactly 0.0 and never reached the check of the given values; three are tested now.
- **Defect** D04.12 — found: review · at: Track A diff · cause: implementation · made: Day 04 ·
  catchable: review · the implementer moved the signs-turned case of C04.1 into a test that
  C04.1's `Test:` line does not name, and `limit`'s docstring spoke of "limits opened"; both fixed.
- **Defect** D04.13 — found: track-reviewer · at: Track A diff · cause: implementation · made: Day 04 ·
  catchable: track-reviewer · no test reached `luck`'s float deviation of exactly 0.0 nor ν = 1;
  amounts that differ but give the same float, and 1, 2 (0.1024), are tested now.
- **Defect** D04.14 — found: track-reviewer · at: Track A diff · cause: implementation · made: Day 04 ·
  catchable: track-reviewer · `luck`'s check of fewer than two days was a branch no test could
  see, the check of equal amounts already gives 1 there; it is removed.
- **Defect** D04.15 — found: track-reviewer · at: Track A diff · cause: process · made: Day 04 ·
  catchable: track-reviewer · the PR draft did not say that C04.2 to C04.4 were seen red by the
  missing file, not by the missing name their Red today gives.
- **Defect** D04.16 — found: track-reviewer · at: Track B brief · cause: process · made: Day 04 ·
  catchable: track-reviewer · the brief ran seen-red once on all three tests with one `--expect`,
  which one test's message alone would satisfy; it now runs once per test.
- **Defect** D04.17 — found: track-reviewer · at: Track B brief · cause: process · made: Day 04 ·
  catchable: track-reviewer · the brief looked up each day's row with `list.index`, millions of
  compares over Track C's 200 sets; the first row is found once now.
- **Defect** D04.18 — found: track-reviewer · at: Track B diff · cause: process · made: Day 04 ·
  catchable: track-reviewer · C04.5's test compared the eight daily amounts as one list, whose
  failure message `break.py` refuses ("[N chars]"); each day is compared on its own now.
- **Defect** D04.19 — found: track-reviewer · at: Track B diff · cause: implementation · made: Day 04 ·
  catchable: track-reviewer · no test started holding after the set's first row, nor ran a test
  of one day or none, which Track C's trial and the spec's rules need; a fourth test does now.
- **Defect** D04.20 — found: track-reviewer · at: Track B diff · cause: implementation · made: Day 04 ·
  catchable: track-reviewer · same-as: D04.14 · `above_holding`'s case for no days gave what the
  general path gives, a branch no test could see; it is removed.
- **Defect** D04.21 — found: track-reviewer · at: Track B diff · cause: process · made: Day 04 ·
  catchable: track-reviewer · the PR draft ticked the pre-push and track-reviewer boxes before
  either had run.
- **Defect** D04.22 — found: track-reviewer · at: Track C brief · cause: spec · made: Day 04 ·
  catchable: auditor · H04.3 counted `main()` in `app/__main__.py` as 46 lines; it is 44 as
  `code-size.py` counts, 47 with the new command.
- **Defect** D04.23 — found: track-reviewer · at: Track C brief · cause: process · made: Day 04 ·
  catchable: track-reviewer · the brief's tests put the last line of the command's stderr in their
  failure message, an absolute path once the command crashes, which `break.py` refuses; they fail
  with fixed words now.
- **Defect** D04.24 — found: track-reviewer · at: Track C brief · cause: process · made: Day 04 ·
  catchable: track-reviewer · the test of In scope's refusal checked only exit 2, which `main`
  also gives for an unknown command; it checks that argparse names `random` now.
- **Defect** D04.25 — found: track-reviewer · at: Track C brief · cause: process · made: Day 04 ·
  catchable: track-reviewer · the test's helper and the command's function had one name,
  `_try_pass_mark`, in two modules; the test's is `_run_trial` now.
- **Defect** D04.26 — found: track-reviewer · at: Track C brief · cause: spec · made: Day 04 ·
  catchable: auditor · no criterion can see the exit code's conditions on the `good` line (95
  passes, 30 trades on average): good prints 100 and 74 under both limits; told in the PR.
- **Defect** D04.27 — found: track-reviewer · at: Track C diff · cause: implementation ·
  made: Day 04 · catchable: track-reviewer · same-as: D04.23 · `test_only_dip`'s `assertIn` put
  argparse's whole usage text, which differs between Python versions, in its failure message;
  fixed words now.
- **Defect** D04.28 — found: track-reviewer · at: Track C diff · cause: spec · made: Day 04 ·
  catchable: auditor · no criterion checks the printed average's value, so rounding down in place
  of half up (73 for 73.63, where the rules say 74) passes every test; told in the PR.
- **Defect** D04.29 — found: track-reviewer · at: Track C diff · cause: process · made: Day 04 ·
  catchable: track-reviewer · same-as: D04.15 · the PR draft ticked "each new test seen red" with
  a fifth test not run through `seen-red.py`, and said every failure message was fixed words.
- **Close, 30 Dec 2026.** `python -m app try-pass-mark dip` on the merged code printed
  `worthless: pass 3, fail 37, not enough evidence 60 of 100; 43 trades on average` and
  `good: pass 100, fail 0, not enough evidence 0 of 100; 74 trades on average`, and exited 0, in
  18 s: the same counts as the trial before the spec, to the set, though the app rounds to the
  cent and the trial did not. The pass mark for dip ideas works as `plan.md` proposes on these
  seeds; `plan.md`'s "not tried" is the maintainer's to change (H04.4).
- Two tests no criterion names carry breaks: `HoldingTest.test_short_and_late_tests` (D04.19),
  cited under C04.5, and `TryPassMarkTest.test_only_dip` (In scope's refusal), cited under C04.8.
  Neither was run through `seen-red.py`; each was seen failing on `main` by hand (#37, #38).
- H04.3 is settled by Track C: `try-pass-mark` is added through `_add_try_pass_mark`.
- **Hand-off** H04.5 → Day 6's spec-auditor (from D04.26 and D04.28): no criterion sees the
  printed average's rounding (half up) or the exit code's conditions on the `good` line; a spec
  that reads the trial's figures again should check them, or say why not.
- **Hand-off** H04.6 → the maintainer, for CLAUDE.md: a track's test that no criterion names
  still gets broken on purpose, but nothing runs it through `seen-red.py` (#37's fourth test and
  #38's `test_only_dip`, D04.29); a brief could list it with its own `--expect`.
- With `--limit 1` the command printed `worthless: pass 46, fail 37, not enough evidence 17 of
  100; 43 trades on average`, the good line unchanged, and exited 1: the 46 of the trial.
- **Defect** D04.30 — found: driver reviewer · at: close · cause: process · made: Day 04 ·
  catchable: self · the close numbered its two new hand-offs H04.4 and H04.5, though H04.4 was
  taken by the maintainer's hand-off on `plan.md`'s "not tried" lines; the dashboard keys a
  hand-off by its ID, so Day 6 citing it would have shown both picked up. Now H04.5 and H04.6.
