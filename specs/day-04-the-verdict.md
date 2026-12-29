# Day 04 — The verdict: more than holding, the chance of luck, the pass mark

**Phase:** 1 · **Depends on:** Day 3 · **Expected PRs:** 5

## Goal
The app gives a test one of three verdicts by `plan.md`'s pass mark, counts a dip idea's profit
against holding the same shares, and has tried that pass mark on invented prices: a worthless dip
idea passes in at most 5 of 100 price sets and a good one in at least 95.

## In scope
- `app/verdict.py`: `luck`, `limit`, `holding`, `above_holding`, `verdict`.
- `app/__main__.py`: the command `try-pass-mark`.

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

**Holding.** `holding(prices, days, money, cost_rate)`: each share gets `money` divided by the
number of shares, to the cent, bought at the first day's close and sold at the last day's, 0.1% a time, to the cent as the tester
rounds. `money` is the average of the idea's amount in the market at the close of each day of the
test but the last: the money that stays in for the next day. To the cent.

**More than holding.** `above_holding(result, prices)` gives, for each day, the idea's profit of
that day minus holding's, and the two totals: after costs, and with both sides' costs doubled. For
a dip idea these are the verdict's numbers: its profit is the total above holding, and its chance
of luck is `luck` of the daily amounts above holding.

**The verdict.** `verdict(trades, profit, profit_costs_doubled, luck, limit)`:

| Trades | Profit after costs | With costs doubled | Chance of luck | Verdict |
|---:|---|---|---|---|
| under 30 | any | any | any | not enough evidence |
| 30 or more | a loss | any | any | fail |
| 30 or more | exactly zero | any | any | not enough evidence |
| 30 or more | a profit | zero or a loss | any | not enough evidence |
| 30 or more | a profit | a profit | at the limit or over | not enough evidence |
| 30 or more | a profit | a profit | under the limit | pass |

## Holding by hand

Day 2's eight days: the idea had 0, 1,000, 1,000, 0, 1,000, 2,000 and 1,000 in the market at the
close of days 1 to 7, 857.14 on average. Holding puts 428.57 into `AAA` at 20.00 and 428.57 into
`BBB` at 50.00, and sells at 20.50 and 51.30: 439.28 and 439.71. Its costs are 0.43 and 0.43 to
buy, 0.44 and 0.44 to sell: 1.74. Holding's profit is 20.11; the idea's was 39.42. **Above holding:
19.31; with costs doubled 33.37 − 18.37 = 15.00.**

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [ ] C04.1 **new** — `luck` gives, to four decimals: 0.0066 for 1, 2, 3, 4, 5; 0.2653 for 3, −1, 4,
      −1, 5, −9, 2, 6; 0.0872 for 0.5, −0.2, 0.1, 0.4, −0.3, 0.2, 0.3, −0.1, 0.2, 0.1. It gives 1
      for one day, for no day, and for five days of the same amount. The same amounts with their
      signs turned give 1 minus the figure. Red today: there is no `app/verdict.py`.
      Test: `LuckTest.test_three_series_by_hand` and `LuckTest.test_no_evidence_is_one`
      Plan: P34 "chance of luck under 5%"
- [ ] C04.2 **new** — For 565 days, a series whose t is 1.6476 has a `luck` of 0.0500 and one whose
      t is 1.9642 of 0.0250, to four decimals; a higher average with the same deviation gives a
      smaller figure. Red today: there is no `luck`.
      Test: `LuckTest.test_565_days`
      Plan: P34 "chance of luck under 5%"
- [ ] C04.3 **new** — `limit` gives 0.05, 0.025, 0.0125 and 0.00625 for 0, 1, 2 and 3 ideas before.
      Red today: there is no `limit`.
      Test: `LimitTest.test_halves_each_time`
      Plan: P34 "2.5% for the second idea that opens the newer prices"
- [ ] C04.4 **new** — `verdict` gives the table's six rows, and at the edges: 29 trades with a loss,
      not enough evidence; 30 trades with a loss of one cent, fail; 30 trades and a profit of
      exactly 0, not enough evidence; a chance of luck equal to the limit, not enough evidence. Red
      today: there is no `verdict`.
      Test: `VerdictTest.test_the_six_rows` and `VerdictTest.test_the_edges`
      Plan: P33 "still a profit with costs doubled"; P35 "A loss with 30 or more trades is a fail"
- [ ] C04.5 **new** — `holding` on Day 2's eight days with 857.14 gives proceeds of 439.28 and
      439.71, costs of 0.43, 0.43, 0.44 and 0.44, and a profit of 20.11. Red today: there is no `holding`.
      Test: `HoldingTest.test_holding_by_hand`
      Plan: P36 "what holding the same shares would have made"
- [ ] C04.6 **new** — `above_holding` on Day 2's run gives 857.14 as the average in the market,
      19.31 above holding after costs and 15.00 with costs doubled; its eight daily amounts add up
      to 19.31. Red today: there is no `above_holding`.
      Test: `HoldingTest.test_above_holding_by_hand`
      Plan: P36 "with the same amount of money in the market on average"; P41 "counted against holding the same shares"
- [ ] C04.7 **new** — On the eight days below, where both shares rise 1% a day, an idea that holds
      both from day 2 to day 8 has a profit of 118.85 and is not above holding: holding gets
      857.15 a share (1,714.29 on average in the market), its profit is 120.04, and
      `above_holding`'s total is −1.19. `AAA`: 20.00, 20.20, 20.40, 20.61, 20.81, 21.02, 21.23,
      21.44. `BBB`: 50.00, 50.50, 51.01, 51.52, 52.03, 52.55, 53.08, 53.61. Red today: there is no
      `above_holding`.
      Test: `HoldingTest.test_a_rising_market_is_no_profit`
      Plan: P41 "Dip and trend ideas are counted against holding the same shares"
- [ ] C04.8 **new** — `python -m app try-pass-mark dip` runs BBRSI's final test, the decisions from
      2024-11-01 on, with the limit 0.05, on the invented `random` sets of seeds 1000 to 1099 and
      the `dip` sets of seeds 5000 to 5099, and prints two lines of the form
      `worthless: pass 3, fail 37, not enough evidence 60 of 100; 43 trades on average`. On the
      `worthless` line `pass` is at most 5. Red today: `app` knows no `try-pass-mark`.
      Test: `TryPassMarkTest.test_worthless_rarely_passes`
      Plan: P37 "the first job of Phase 1 is to try it on invented prices"; P02 "Not a pass, in at least 95 of 100"
- [ ] C04.9 **new** — On the `good` line of that command `pass` is at least 95, and the average
      number of trades is 30 or more. The command exits 0 when both lines meet their mark, and 1
      otherwise. Red today: `app` knows no `try-pass-mark`.
      Test: `TryPassMarkTest.test_good_passes`
      Plan: P04 "Pass, in at least 95 of 100 invented price sets"
- [ ] C04.10 **new** — On each line the three counts add up to 100, and a second run prints the same
      two lines. With the limit set to 1, the `worthless` line's `pass` is over 5: the limit is
      what holds it back. Red today: `app` knows no `try-pass-mark`.
      Test: `TryPassMarkTest.test_counts_add_up` and `TryPassMarkTest.test_without_the_limit`
      Plan: P33 "At least 30 trades, a profit after costs"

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
- The 200 price sets take time: keep `TryPassMarkTest` under a minute, since the kit runs every
  break twice.
