# Day 11 — Pairs: the rule, its invented prices and its planted ideas

**Phase:** 5 · **Depends on:** Day 10 · **Expected PRs:** 7

## Goal
A pairs idea goes through the idea workflow as a strategy file like any other: it buys the cheap
share of a pair and sells the dear one for the same amount, is judged on its own profit after
costs, and its planted ideas, worthless, tuned, good, cheating and changed after the lock, get
the right answers.

## In scope
- `app/pair_prices.py`: `invent_pairs(seed, kind)`, the invented prices of ten pairs.
- `strategies/pairs.py`: the rule of `plan.md`, with `short` and `cover`.
- `app/ideas.py`: the kind `pairs`, judged on the test's own profit.
- `app/__main__.py`: `try-pass-mark pairs` and `planted pairs`; `app/planted_pairs.py`.
  `app/__main__.py` has 372 lines of 400: each command gains its choice and a call, and the
  work of both sits in `app/planted_pairs.py` and the judgment's file.
- `app/planted.py`: what its walk and its judge read of dip alone (the best try's
  `above_holding`, the card's kind `dip`, the list of cheats, the edit after the lock) is given
  by kind, so `app/planted_pairs.py` uses the same walk. `planted dip` prints what it prints
  today, and `tests/test_planted.py`'s dip tests pass unedited.
- The page: a pairs idea's fields and labels in its tables and its summary (`app/summary.py`,
  `app/words.py`), and a column `Side` in the list of its closed trades (`app/trades.py`).
  `app/page.py` has 392 lines of 400, so the choice of fields by kind goes in a file of its own.
  `tests/test_page.py`, `tests/test_summary.py` and `tests/test_trades.py` pass unedited.
- `planted/`: three pairs strategies that cheat.
- Tests edited: `tests/test_ideas.py` (C11.15, Track C) and `tests/test_planted.py`, whose
  `test_other_kinds_are_not_built` is removed in Track E (C11.13, C11.14).
- `tests/shards.py`: the slow tests of C11.10 and C11.11 under shard 4 (H11.5).

## Out of scope
- The trend idea — Day 12. `planted trend` stays `not built yet`.
- The chart of a pair's gap, and a short sale's marks — Day 13.
- Choosing pairs by a search (the best pair of N shares) and tests of whether a gap "comes
  back": `plan.md` names the ten pairs and no such test — not planned.
- The other exit of the notebooks (half a deviation from the average): `plan.md` leaves it out.
- A real pairs idea on real prices: the maintainer's, after Day 13 (H11.3).

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | the invented prices of ten pairs: C11.1, C11.2 |
| B | | the rule as a strategy file, and the hand pair: C11.3–C11.6 |
| D | | the judgment of a pairs run, and the pass mark tried for pairs with it: C11.10 |
| C | | the kind `pairs` in the idea workflow, with Track D's judgment: C11.7–C11.9, C11.15 |
| E | | the planted pairs ideas: C11.11–C11.14 |

The tracks run in the table's order, D before C. Track D writes the judgment of a pairs run
(its pairs, its profit, its profit with costs doubled and its luck, worked out on each day's
change of the value), which C11.8 and C11.10 both use. Track D may stop the Day: see "Stopping
point" in the Notes.

Breaks recorded by earlier Days stop applying when their code changes, as D10.46 and D10.47 did.
Before its PR, each of Tracks D, C and E runs every break in force on the files it edits, and
re-records or retires each whose find or report changed (`specs/README.md`, "Re-record"); its PR
names them. Four are known:

- Track D: Day 4's "a kind other than dip accepted" finds `choices=("dip",)`, which
  `try-pass-mark` changes; it is recorded again on the new choices.
- Track C: Day 5's "C05.2 the kind pairs built" finds `KINDS = ("dip",)`; C11.15's break
  builds `trend` instead.
- Track C: Day 5's "C05.2 a home inside the repository" keeps its find, but its report becomes
  `'kind "trend" is not built yet' != ...`: Track C re-takes its report in `day-05.json` and the
  matching `broken:` line of `specs/day-05-the-idea-workflow.md`.
- Track E: Day 6's "an idea not built yet exits 0" runs `test_other_kinds_are_not_built`,
  which Track E removes; C11.14's break runs the same edit on `test_trend_is_not_built`.

## The rules, exactly

**The prices.** `invent_pairs(seed, kind)`, `kind` `random` or `good`, gives a `Prices` of the
twenty shares and 2,869 days of `invent`. A pair is two neighbours in the share order: `S01` and
`S02`, `S03` and `S04`, and so on. The second share of each pair is the one
`invent(seed, "random")` gives; the first is the second × e to the power of the gap, to the cent.
The gap of a day is the gap of the day before, whole for `random` and × 0.5^(1/20) for `good`,
plus that day's movement, as `prices()` in `checks/pairs_prices.py` works it out. Any other kind
raises `ValueError`: `kind must be random or good, not '<kind>'`.

**The rule.** `strategies/pairs.py`, `SETTINGS = {"days": 60, "wide": 2.0}`. For each pair, the
gap of a day is the logarithm of the first share's close minus that of the second's. Its average
and its deviation (divided by `days` − 1) are taken over the last `days` days, today included; a
day before the `days`-th has none and decides nothing.

- The first share is dear when the gap is more than `wide` deviations above the average: `short`
  says yes for the first share and `buy` for the second.
- It is cheap when the gap is more than `wide` deviations below: `buy` for the first, `short`
  for the second.
- `sell` says yes for the first share and `cover` for the second on every day the gap is at or
  above the average; `sell` for the second and `cover` for the first on every day it is at or
  below. The tester closes only what is open, so each trade closes when the gap is back at its
  average.
- An odd number of shares raises `ValueError`: `pairs needs an even number of shares, not <n>`.

**The hand pair.** Eight days from 2024-01-02, `days` 3 and `wide` 1.0, 1,000 a trade. `BBB`
closes at 100.00 every day; `AAA` at 100.00, 100.00, 100.00, 110.00, 110.00, 100.00, 105.00,
105.00. On day 4 the gap is 1.15 deviations above its average (the deviation of days 2 to 4 is
0.0550 divided by `days` − 1; divided by `days` it would be 0.0449 and the gap 1.41 deviations): `AAA` is sold short and `BBB`
bought at day 5's close. On day 6 the gap is under its average: both close at day 7's close. The
gap of day 6 is also 1.15 deviations under, so `AAA` is cheap; nothing opens, as a share whose
trade closes on a day opens none that day (Day 10), and day 7 decides nothing to open.

| Share | Side | Shares | `proceeds` | `amount` | Costs | `borrow` | `profit` |
|---|---|---:|---:|---:|---:|---:|---:|
| `AAA` | short | 9.0909… | 1,000.00 | 954.55 | 1.00 and 0.95 | 0.15 | 43.35 |
| `BBB` | long | 10 | 1,000.00 | 1,000.00 | 1.00 and 1.00 | 0.00 | −2.00 |

The run's profit is 41.35. Borrowing: 0.02 ÷ 252 × 909.09 on day 6 and × 954.55 on day 7,
0.1479 together.

**Judging a pairs idea.** For a card of the kind `pairs`:

- its `trades` are its pairs: the trades whose `side` is `short`;
- a try on the older prices is `good enough` with 30 pairs or more and a profit after costs
  above 0, and its line of the record holds `profit` (the run's, as a text) where a dip idea's
  holds `above_holding`;
- the final test's verdict is `verdict(pairs, profit, profit with costs doubled, luck, limit)`,
  the luck worked out on each day's change of the value (the first day's against the cash at the
  start); its line holds `profit` and `profit_costs_doubled`, and no `above_holding`,
  `above_holding_costs_doubled` or `holding`;
- the card's pass mark reads `good enough with 30 pairs or more and a profit after costs on the
  older prices`;
- on the page, a try's row and the final table show `profit` where a dip idea's show
  `above_holding`, the final table `profit_costs_doubled` too and no `holding`. In the summary
  and both tables, `trades` is labelled `Pairs`, `profit` `Profit after costs` and
  `profit_costs_doubled` `Profit, costs doubled`; the summary writes both amounts as money, as
  it writes `above_holding`. An idea with tries and no verdict has the same try cards. `words.LABELS`
  gains `profit_costs_doubled`, and the by-kind file of In scope holds a pairs idea's labels as well
  as its fields (`words.LABELS` keeps `Trades` and `Profit`); its `profit`, `Profit`, stays the label of each trade's profit;
- the list of a pairs idea's closed trades keeps one line a share and gains a column `Side`,
  `long` or `short`, so a short sale's `Sold` before its `Bought` reads as one; its part still
  says `<test>: <n> trades`, twice the `Pairs` above it. A dip idea's list is as before.

The limit for luck is the one of every kind: a pairs idea that opens the newer prices after one
other idea gets 0.025.

**The planted pairs ideas.** As Day 6's for dip, each set in a home of its own:

| Idea | Prices | Sets | Right answer |
|---|---|---|---|
| worthless | `invent_pairs(seed, "random")`, seeds 1000–1099 | 100 | not a pass in at least 95 |
| tuned: `days` 30, 60, 90; for each, `wide` 1.5, 2.0, 2.5. The try with the highest profit, the first of equal ones, is locked if it was good enough, and tested, as Day 6's tuned idea | the same | 100 | not a pass in at least 95 |
| good | `invent_pairs(seed, "good")`, seeds 5000–5099 | 100 | pass in at least 95 |
| cheating: `planted/pairs_whole_history.py`, `planted/pairs_ahead.py`, `planted/pairs_ratio_of_means.py` | seed 1, `random` | 1 each | refused, with the reason |
| changed after its lock | seed 5000, `good` | 1 | refused, with the reason |

`pairs_whole_history.py` measures the gap against the average and deviation of every day;
`pairs_ahead.py` reads the gap 5 days ahead; `pairs_ratio_of_means.py` takes the gap as the first
close minus the second × (the average of the first over every day ÷ that of the second), with
the 60-day rule on top. `python -m app planted pairs` prints one line an idea, seven lines, and
exits 0 only if each is right.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [x] C11.1 **new** — For seeds 1 to 5 and both kinds, `invent_pairs` gives the same closes as
      `prices()` in `checks/pairs_prices.py`, every one of them, and the days and shares of
      `invent`; the second share of each pair equals `invent(seed, "random")`'s. A kind `dip`
      raises `kind must be random or good, not 'dip'`. Red today: there is no
      `app/pair_prices.py`.
      Test: `PairPricesTest.test_same_as_the_reference` and `PairPricesTest.test_other_kinds`
      Plan: P07 "on invented prices that fit it"
      Evidence: `PairPricesTest.test_same_as_the_reference` and `PairPricesTest.test_other_kinds` (#154), seen red first on `main`'s code with the Track's other tests (`FAILED (errors=21)`, each `No module named 'app.pair_prices'`).
      broken: C11.1 the first share rounded down → AssertionError: False is not true
      broken: C11.1 another kind accepted → AssertionError: ValueError not raised
- [x] C11.2 **new** — The effect is in the `good` prices and not in the `random` ones: worked
      out from the closes of the ten pairs together (`half_life` in `checks/pairs_prices.py`),
      the gaps of `good` halve in 18 to 24 days for each of seeds 1 to 5 (21.2, 20.4, 21.3, 21.1
      and 20.7 when this was written), and those of `random` in more than 1,000 days or not at
      all. Red today: there is no `app/pair_prices.py`.
      Test: `PairPricesTest.test_the_gap_comes_back_or_does_not`
      Plan: P07 "on invented prices that fit it"
      Evidence: `PairPricesTest.test_the_gap_comes_back_or_does_not` (#154), seen red first with C11.1's (`No module named 'app.pair_prices'`); `python -m checks.pairs_prices` on this branch printed the half-lives under "Verify" in the PR.
      broken: C11.2 the good gap halves in 40 days → AssertionError: False is not true
- [x] C11.3 **new** — On the eight days of the hand pair, `strategies/pairs.py` with `days` 3
      and `wide` 1.0 decides: on day 4, `short` for `AAA` and `buy` for `BBB`, and no `buy` for
      `AAA` or `short` for `BBB`; on day 6, `cover` for `AAA` and `sell` for `BBB`; nothing on
      days 1 and 2, and on day 3, where the gap equals its average, `sell` and `cover` for both
      shares and no `buy` or `short`. With `wide` 1.2 instead, day 4 decides no `short`
      for `AAA` (1.15 deviations; a deviation divided by `days` would give 1.41 and a `short`),
      and `SETTINGS` is `{"days": 60, "wide": 2.0}`. With three shares it raises `pairs needs an even number of shares, not 3`.
      Red today: there is no `strategies/pairs.py`.
      Test: `PairsRuleTest.test_dear_and_cheap` and `PairsRuleTest.test_an_odd_number_of_shares`
      Plan: P52 "buy the cheap one and sell the dear one for the same amount";
      P53 "more than 2 standard deviations from the average of the last 60 days"
      Evidence: `PairsRuleTest.test_dear_and_cheap` and `PairsRuleTest.test_an_odd_number_of_shares` (#157), seen red first on `main`'s code (`AssertionError: False is not true : there is no strategies/pairs.py`).
      broken: C11.3 the deviation divided by days → AssertionError: False is not true : True != False
      broken: C11.3 three shares accepted → AssertionError: ValueError not raised
- [x] C11.4 **new** — `run` on the hand pair gives the two trades of the table, each field to
      the cent, both `decided` 2024-01-05, opened on 2024-01-08 and closed on 2024-01-10, and
      the profit 41.35. Red today: there is no `strategies/pairs.py`.
      Test: `PairsRuleTest.test_the_hand_pair`
      Plan: P58 "Both shares are booked"; P53 "the trade closes when the gap is back at that average"
      Evidence: `PairsRuleTest.test_the_hand_pair` (#157), seen red first with C11.3's (`there is no strategies/pairs.py`).
      broken: C11.4 cover on the wrong side of the average → AssertionError: 3 != 2
- [x] C11.5 **new** — On `invent_pairs(1, "good")` with the settings of `plan.md`, every trade
      of `strategies/pairs.py` has its partner: for each short sale there is one trade of the
      other share of its pair with `side` `long`, the same `decided` and the same two days of
      opening and closing, and no trade is without one; every `amount` of a long and every
      `proceeds` of a short is 1,000.00. Red today: there is no `strategies/pairs.py`.
      Test: `PairsRuleTest.test_both_shares_are_traded`
      Plan: P55 "only one of the two shares was traded"; P58 "Both shares are booked"
      Evidence: `PairsRuleTest.test_both_shares_are_traded` (#157), seen red first with C11.3's (`there is no strategies/pairs.py`).
      broken: C11.5 the cheap share not bought when the first is dear → AssertionError: False is not true : 1205 != 253
- [x] C11.6 **new** — A pair whose closes are 2,500.00 and 3.00 trades 0.4 of the one share and
      333.33… of the other, 1,000.00 each: no number of shares is rounded to a whole. `load`
      takes `strategies/pairs.py` (it imports `numpy` only), and `uses_the_future` gives `None`
      for it on `invent_pairs(seed, "random")`, seeds 1 to 3. Red today: there is no
      `strategies/pairs.py`.
      Test: `PairsRuleTest.test_part_shares` and `PairsRuleTest.test_it_reads_no_future`
      Plan: P52 "for the same amount"; P47 "each a strategy file in the same tester"
      Evidence: `PairsRuleTest.test_part_shares` and `PairsRuleTest.test_it_reads_no_future` (#157), seen red first with C11.3's (`there is no strategies/pairs.py`).
      broken: C11.6 shares rounded to a whole → AssertionError: False is not true : Decimal('0') != Decimal('0.4')
      broken: C11.6 the average of every day → AssertionError: 'used the future: the decision to short S01 on 2016-03-25 changes when the prices after 2017-08-23 are taken away' is not None
- [x] C11.7 **new** — `propose` takes a card of the kind `pairs`, and the card's pass mark reads
      `good enough with 30 pairs or more and a profit after costs on the older prices`. A try
      of it on the older prices of `invent_pairs(5000, "good")` records `trades` as the number
      of its short sales, `profit` as the run's, no `above_holding`, and `good enough` or
      `failed` by the rule above. Red today: `propose` raises `kind "pairs" is not built yet`.
      Test: `PairsIdeaTest.test_a_try_counts_pairs_and_profit`
      Plan: P47 "two more kinds of idea"; P33 "At least 30 trades, a profit after costs"
      Evidence: `PairsIdeaTest.test_a_try_counts_pairs_and_profit` (#161), seen red first on `main`'s code with the file's first five tests (`FAILED (errors=5)`, each `ValueError: kind "pairs" is not built yet`).
      broken: C11.7 every trade counted, not the pairs → AssertionError: 826 != 413
      broken: C11.7 good enough without 30 pairs → AssertionError: 'good enough' != 'failed'
      broken: C11.7 good enough without a profit → AssertionError: 'good enough' != 'failed'
- [x] C11.8 **new** — The final test of a locked pairs idea records `verdict`, `trades`,
      `profit`, `profit_costs_doubled`, `luck` and `limit`, and no `above_holding`,
      `above_holding_costs_doubled` or `holding`: `profit` equals
      the run's on the newer prices, `luck` equals `luck` of the daily changes of its value, and
      `verdict` equals `verdict` of those five. In a home where a dip idea opened the newer
      prices first, its `limit` is 0.025. Red today: `propose` raises
      `kind "pairs" is not built yet`.
      Test: `PairsIdeaTest.test_the_final_test` and `PairsIdeaTest.test_one_limit_for_every_kind`
      Plan: P38 "the limit for luck gets stricter with each one, whatever its kind";
      P33 "still a profit with costs doubled"
      Evidence: `PairsIdeaTest.test_the_final_test` and `PairsIdeaTest.test_one_limit_for_every_kind` (#161; the judgment from #160), seen red first with C11.7's (`kind "pairs" is not built yet`).
      broken: C11.8 the luck of the final test above holding → AssertionError: False is not true : the luck is not the daily's
      broken: C11.8 a limit of its own for pairs → AssertionError: False is not true : the pairs limit is not 0.025
- [x] C11.9 **new** — The page of a pairs idea with a verdict shows `profit` and
      `profit_costs_doubled` in its final table and `profit` in each try's row, each the record's
      text, and no `above_holding` or `holding`; its summary's cards read `Pairs`,
      `Profit after costs` and `Profit, costs doubled`, each amount written as money. The list
      of its closed trades has the column `Side`, `short` on each short sale's line. A pairs idea
      with tries and no verdict shows the same try cards and raises nothing. A dip idea's page
      in the same home is as before, with no `Side`. Red today: no pairs idea can be proposed.
      Test: `PairsIdeaTest.test_the_page_of_a_pairs_idea` and
      `PairsIdeaTest.test_the_page_before_a_verdict`
      Plan: P21 "Every number on it matches the record"
      Evidence: `PairsIdeaTest.test_the_page_of_a_pairs_idea` and `PairsIdeaTest.test_the_page_before_a_verdict` (#161), seen red first with C11.7's (`kind "pairs" is not built yet`).
      broken: C11.9 trades labelled Trades → AssertionError: False is not true : the summary's labels are not the pairs labels
      broken: C11.9 no Side in the list of trades → AssertionError: False is not true : a final trade has no side
      broken: C11.9 a try card holding above_holding → AssertionError: False is not true : the summary's cards before a verdict are not the try's
      broken: C11.9 a kind that is not text looked up → FAILED (errors=1)
- [x] C11.10 **new** — `python -m app try-pass-mark pairs` prints one line for `worthless`
      (`invent_pairs`, `random`, seeds 1000–1099) and one for `good` (`good`, seeds 5000–5099)
      in the words of `try-pass-mark dip`, counting pairs as trades, and exits 0: the worthless
      idea passes in at most 5 sets of 100, the good one in at least 95, with 30 pairs or more
      on average. Red today: `try-pass-mark` knows `dip` only, and exits 2.
      Test: `TryPassMarkPairsTest.test_the_pass_mark_holds_for_pairs`
      Plan: P49 "Each has its own planted ideas, worthless, tuned, good and cheating, and gets them right"
      Evidence: `TryPassMarkPairsTest.test_the_pass_mark_holds_for_pairs` (#160), seen red first on `main`'s code (`try-pass-mark knows dip only: it exits 2 on pairs`); `python -m app try-pass-mark pairs` on this branch under "Verify" in the PR.
      broken: C11.10 the good line on random gaps → AssertionError: 0 not greater than or equal to 95
- [x] C11.11 **new** — Of 100 sets each: the planted worthless pairs idea is not a pass in at
      least 95, the tuned one counts 9 tries a set and is not a pass in at least 95, and the
      good one is a pass in at least 95. Red today: there is no `app/planted_pairs.py`.
      Test: `PlantedPairsTest.test_worthless_does_not_pass`, `PlantedPairsTest.test_tuned_does_not_pass`,
      `PlantedPairsTest.test_tuned_counts_9_tries` and `PlantedPairsTest.test_good_passes`
      Plan: P49 "Each has its own planted ideas, worthless, tuned, good and cheating, and gets them right";
      P07 "Each kind of idea (dip, pairs, trend) gets its own five"
      Evidence: `PlantedPairsTest.test_worthless_does_not_pass`, `test_tuned_does_not_pass`, `test_tuned_counts_9_tries` and `test_good_passes` (#164); `test_good_passes` seen red first on `main`'s code (`No module named 'app.planted_pairs'`), the other three not run for seen red, each taking minutes (#164).
      broken: C11.11 the good pairs on random prices → AssertionError: ['not locked', 'not locked', 'not locked']
      broken: C11.11 the worthless pairs on good prices → AssertionError: ['pass', 'pass', 'pass']
      broken: C11.11 the tuned pairs on good prices → AssertionError: ['pass', 'pass', 'pass']
      broken: C11.11 the tuned pairs without wide 2.5 → AssertionError: [6, 6, 6]
- [x] C11.12 **new** — Each of the three planted pairs cheats is refused on its first try, with
      a reason that starts `used the future: the decision to `; `pairs_whole_history.py`'s and
      `pairs_ahead.py`'s end ` are taken away`, the check Day 10 added. A pairs idea whose
      strategy file is edited after its lock is refused at the final test with the reason Day
      6's changed idea gets. Red today: there is no `app/planted_pairs.py`.
      Test: `PlantedPairsTest.test_the_three_cheats_are_refused` and
      `PlantedPairsTest.test_changed_after_its_lock_is_refused`
      Plan: P49 "Each has its own planted ideas, worthless, tuned, good and cheating, and gets them right";
      P40 "become extra planted cheats"
      Evidence: `PlantedPairsTest.test_the_three_cheats_are_refused` and `PlantedPairsTest.test_changed_after_its_lock_is_refused` (#164), seen red first with C11.11's (`FAILED (errors=7)`, `No module named 'app.planted_pairs'`).
      broken: C11.12 the ahead cheat reads today → AssertionError: 'not locked' != 'refused'
      broken: C11.12 the pairs copy not edited before its final test → AssertionError: 'pass' != 'refused'
      broken: C11.12 the whole-history cheat on a gap of prices, not logarithms → AssertionError: False is not true : pairs_whole_history.py
- [x] C11.13 **new** — `python -m app planted pairs` prints seven lines, one an idea, in the
      words of `planted dip`, and exits 0. With a stand-in for the runs in `app.planted_pairs`
      that makes one answer wrong (each of the seven in turn, the pairs cheats' names included),
      its judge gives seven lines with exactly that one starting `WRONG:`, and `planted pairs`
      prints seven lines, one `WRONG:`, and exits 1. Red today: `planted pairs` prints
      `kind "pairs" is not built yet`, one line, and there is no `app/planted_pairs.py`.
      Test: `PlantedPairsCommandTest.test_seven_lines` and `PlantedPairsCommandTest.test_a_wrong_answer_fails_the_command`
      Replaces: C06.9 — was: `python -m app planted pairs` and `planted trend` print `kind "pairs" is not built yet`, or `"trend"`, and exit 1
      Plan: P07 "Each kind of idea (dip, pairs, trend) gets its own five"
      Evidence: `PlantedPairsCommandTest.test_seven_lines` and `PlantedPairsCommandTest.test_a_wrong_answer_fails_the_command` (#164), seen red first with C11.11's (`No module named 'app.planted_pairs'`); `python -m app planted pairs` on this branch under "Verify" in the PR.
      broken: C11.13 the pairs judge counting 27 tries → AssertionError: False is not true : line 2: WRONG: tuned: not a pass in 100 of 100 (53 reached the newer
      broken: C11.13 a pairs cheat judged by the dip names → FAILED (errors=17)
- [x] C11.14 **hold** — `python -m app planted trend` prints `kind "trend" is not built yet` and
      exits 1: C06.9's half that stays, in a test of its own as Track E removes
      `test_other_kinds_are_not_built`. Broken once: Day 6's "an idea not built yet exits 0"
      (`return 1` to `return 0`) on the new test.
      Test: `PlantedPairsCommandTest.test_trend_is_not_built`
      Plan: P07 "Each kind of idea (dip, pairs, trend) gets its own five"
      Evidence: `PlantedPairsCommandTest.test_trend_is_not_built` (#164), green on `main` and on the branch; the Verify run on this branch.
      broken: C11.14 an idea not built yet exits 0 → AssertionError: 0 != 1
- [x] C11.15 **hold** — `propose` refuses, with the lines `test_propose_refuses` holds today and no line added to the
      record, the six cards it refuses today other than the kind `pairs` (no reason, capital
      letters in a name, settings not the strategy's, a strategy that imports `os`, a name that
      is not text, a name proposed twice) and a home inside the repository; and a card of the kind
      `trend` with `kind "trend" is not built yet`. The home's case proposes a `trend` card, so
      that without the home's check nothing is written in the repository. Broken once: `KINDS`
      with `trend` added. Track C edits `CardTest.test_propose_refuses`, whose case 2 is `pairs` today.
      Test: `CardTest.test_propose_refuses`
      Replaces: C05.2 — was: `propose` refuses seven cards, one of them of the kind `pairs` with `kind "pairs" is not built yet`
      Plan: P18 "Idea card"; P12 "the results of real ideas"
      Evidence: `CardTest.test_propose_refuses` (#161, its cases 2 and the home's now `trend`), green on `main` and on the branch; the Verify run on this branch.
      broken: C11.15 the kind trend built → AssertionError: ValueError not raised

## Verify
```bash
python -m unittest tests.test_pair_prices tests.test_pairs_rule tests.test_pairs_idea tests.test_planted_pairs
python -m unittest tests.test_ideas.CardTest.test_propose_refuses tests.test_planted tests.test_page tests.test_summary tests.test_trades
python -m checks.pairs_prices
python -m app try-pass-mark pairs
python -m app planted pairs
```

## Notes
- Written on 31 Dec 2026 with Days 9, 10, 12 and 13, before Day 10's short sale existed. Read
  by the spec-auditor on 1 Jan 2027, on `a2db7a8`; the spec change fixed what it found (D11.4 to
  D11.14), and its recheck what the fixes missed (D11.15).
- **Assumed:** the planted runs' workers start by `spawn` (`app/planted.py`) on Windows and on
  CI's Linux alike, and a CI test job stops at 8 minutes (`tests.yml`). Nothing else of the outside.
- Picks up H06.2 (the planted ideas of pairs) and H10.3 (how a strategy that sells short is
  judged).
- **Tried while writing:** only the prices. `python -m checks.pairs_prices` printed the
  half-lives C11.2 quotes. The pass mark for pairs was tried in `checks/pass_mark.py`, on other
  invented prices, 2,500 a share and a tester of its own: worthless passed in 0.9% of 4,000
  sets and "halves in 20 days" in 98% (`plan.md`, "Choices"). Nothing has run a pairs idea
  through the app's tester: it cannot sell short before Day 10.
- **Stopping point.** Track D runs before Tracks C and E. If the worthless idea passes in more
  than 5 sets or the good one in fewer than 95, the Day stops there and the maintainer decides:
  other invented prices (a gap that halves in 10 days passed in 100% in the trial) or a change
  to `plan.md`. Track E's criteria are not weakened to fit.
- **Decided here, not in `plan.md`:** the gap is the difference of the logarithms, which needs
  no fitted number (the notebooks use five gaps, three of them fitted on every day); the
  deviation divides by `days` − 1, as `checks/pass_mark.py` did; a pair closes on the first day
  its gap is at or past the average, not only on the day it equals it; a pairs idea's trades
  are counted as pairs, as that trial counted them.
- **Known limit:** the tuned idea searches settings only. A search over which shares to pair,
  and a ratio typed in from the same history, are tuning no check for a future price can see;
  the ten pairs are named by `plan.md`, by business.
- The 300 runs of the three planted pairs ideas take about as long as Day 6's (H02.2, H03.3).
- **Hand-off** H11.1 → Day 11's spec-auditor: C05.2 refuses a card of the kind `pairs`, in
  `test_propose_refuses`, the second of its six cases (`tests/test_ideas.py`). C11.7 changes that
  one case, and a `Replaces: C05.2` line retires all six: the Day's spec change writes the
  criterion that replaces C05.2 with its five other refusals kept, and `trend` as the kind not
  built. `PASS_MARK` is read at one place in `app/ideas.py`; the test keeps a copy of its own for
  a dip card. Not settled: whether Day 9's summary
  takes its fields from `FINAL_FIELDS`, which C11.9 varies by kind.
  **Settled by the spec change:** C11.15 replaces C05.2. The test has eight subtests, not six,
  and it refuses six cards other than the kind `pairs`, all kept, with the home's case; the home's case
  proposes a `trend` card, since with `pairs` built a break of the home's check writes into the
  repository (D11.6). The summary and the tables take their fields by kind from one file (In scope).
- **Hand-off** H11.2 → Day 13: `strategies/pairs.py` gains its chart's parts there, which
  changes its text and so the fingerprint of an idea locked on it.
- **Hand-off** H11.3 → the maintainer, after Day 13: propose the real pairs idea on the ten
  pairs of `plan.md`. It is the second idea to open the newer prices, so its limit is 2.5%.
- **Hand-off** H11.4 → Day 11's spec-auditor, from the plan-auditor at the end of Phase 2: a pairs
  idea's page would mislead. C11.7 and C11.8 count `trades` as pairs, but the list of closed trades
  (`app/trades.py`) counts one line a share, so the page shows N trades at the top and about 2N below.
  That list has no `side`, so a short sale reads "Bought" after "Sold" and nothing says why. C11.9's
  label for `profit` is not the one in `app/words.py`, which the list shares, and
  `profit_costs_doubled` has no label there. The Day's spec change says what the page shows for each.
  **Settled by the spec change:** "Judging a pairs idea" and C11.9: `trades` is labelled `Pairs`
  on a pairs idea, the list of its trades gains `Side`, `profit_costs_doubled` gets a label in
  `words.LABELS`, and the summary writes both profits as money, with or without a verdict.
- **Hand-off** H11.5 → Day 11's spec-auditor and its tracks: which CI job runs the slow tests. The
  maintainer's decision of 31 Dec 2026: a test job keeps its 8 minutes, and one job is added, shard 4.
  The tests of C11.10 and C11.11 are named under 4 in `SLOW` in `tests/shards.py`, those that share
  one set of runs together. If shard 4 passes 6 minutes on a pull request, move a group to the
  shortest other shard; the limit does not move. "A track's breaks replay" stops at 30 minutes, and
  Day 6's took up to 24: record a break of these tests on a command that works out few price sets.
  Shard 4 already exists (`b8d8cbd`) and took 37 s on `a2db7a8`'s run, shard 2 5.3 minutes: the
  tracks only name their tests under it.
- **Hand-off** H11.6 → the maintainer, before H11.3: give BBRSI its final test on real prices first. It
  can run from 1 January 2027, as `final` needs prices to 31 December 2026. The limit for luck counts the ideas
  that have opened the newer prices, so a pairs idea that goes first takes BBRSI's 5%.
- The new tests' files: `tests/test_pair_prices.py`, `tests/test_pairs_rule.py`,
  `tests/test_pairs_idea.py`, and `tests/test_planted_pairs.py` for `TryPassMarkPairsTest`,
  `PlantedPairsTest` and `PlantedPairsCommandTest`.
- **Defect** D11.1 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 11 · catchable: spec-change PR · C11.3 said the rule decides nothing on days 1 to 3; day 3 is the third of
  `days` 3, its gap equals its average, and `sell` and `cover` say yes. The hand pair also did
  not say why `AAA`, cheap on day 6, is not bought.
- **Defect** D11.2 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 11 · catchable: spec-change PR · In scope left out the page, which C11.9 changes, and "the tables" covered
  a try's row that no criterion checked.
- **Defect** D11.3 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 11 · catchable: spec-change PR · Verify ran no test file for C11.10 to C11.13.
- **Defect** D11.4 — found: auditor · at: audit · cause: spec · made: Day 11 · catchable: auditor · C11.13 asked `planted trend` to print `not built yet` and exit 1 as a `new` test; Day 6's C06.9 makes it true today. It is C11.14, a `hold`.
- **Defect** D11.5 — found: auditor · at: audit · cause: spec · made: Day 11 · catchable: auditor · making `pairs` a kind turns C05.2's case 2 red, and no criterion carried `Replaces: C05.2`, as H11.1 asked; H11.1 also counted six subtests of eight. C11.15 replaces it.
- **Defect** D11.6 — found: auditor · at: audit · cause: spec · made: Day 11 · catchable: auditor · the home-in-the-repository case of `test_propose_refuses` proposes a `pairs` card: with `pairs` built, Day 5's break of the home's check left `no-such-home/` in the repository when replayed. C11.15 moves it to `trend`.
- **Defect** D11.7 — found: auditor · at: audit · cause: spec · made: Day 11 · catchable: auditor · three breaks recorded by Days 4, 5 and 6 stop applying in Tracks D, C and E, and the spec named none (as D10.46 and D10.47). The Tracks section now says which track retires and re-records each.
- **Defect** D11.8 — found: auditor · at: audit · cause: spec · made: Day 11 · catchable: auditor · C11.13's "with one answer made wrong it exits 1" was true today (`planted pairs` exits 1); it now asks for seven lines with exactly one `WRONG:`, through a stand-in in `app.planted_pairs`.
- **Defect** D11.9 — found: auditor · at: audit · cause: spec · made: Day 11 · catchable: auditor · H11.4 was left open: the trades list's count and `side`, the clash of `Profit` labels, `profit_costs_doubled` missing from `words.LABELS` (a `KeyError` in the summary), the summary's money fields and try cards before a verdict. Settled in "Judging a pairs idea" and C11.9.
- **Defect** D11.10 — found: auditor · at: audit · cause: spec · made: Day 11 · catchable: auditor · C11.8 and the rule said "no `holding`" only; a dip verdict line also holds `above_holding` and `above_holding_costs_doubled`.
- **Defect** D11.11 — found: auditor · at: audit · cause: spec · made: Day 11 · catchable: auditor · nothing could tell a deviation divided by `days` − 1 from one divided by `days` on the hand pair, and nothing checked `SETTINGS`. C11.3 adds `wide` 1.2 on day 4 and `SETTINGS`. The auditor's figure for day 4's deviation, 0.0504, was recounted as 0.0550.
- **Defect** D11.12 — found: auditor · at: audit · cause: spec · made: Day 11 · catchable: auditor · In scope left out `app/planted.py`, whose walk and judge read dip alone, `app/__main__.py`'s 372 of 400 lines, and the tuned idea's lock, worded unlike Day 6's.
- **Defect** D11.13 — found: auditor · at: audit · cause: spec · made: Day 11 · catchable: auditor · the table ordered the tracks A to E while the Notes ran D before C, and no track owned the judgment of a pairs run that C11.8 and C11.10 both use. Track D owns it, and the table is in the order the tracks run.
- **Defect** D11.14 — found: auditor · at: audit · cause: spec · made: Day 11 · catchable: auditor · `app/page.py` has 392 lines, not 393; H11.5 said shard 4 is added, it exists; the Notes had no `Assumed` line.
- **Defect** D11.15 — found: auditor · at: recheck · cause: spec · made: Day 11 · catchable: auditor · the recheck: the fix named three earlier breaks and missed Day 5's "a home inside the repository", whose report changes when the home's case moves to `trend`, and C11.15 quoted C05.2 for a line only the test holds.
- **Defect** D11.16 — found: review · at: spec-change PR · cause: spec · made: Day 11 · catchable: spec-change PR · the spec change added C11.14 and C11.15 and left the Day table of `specs/README.md` at 13 criteria for Day 11; it gives 15.
- **Defect** D11.17 — found: self · at: spec-change PR · cause: spec · made: Day 11 · catchable: spec-change PR · found while fixing D11.16: Day 12's C12.11 replaced C11.13 for `planted trend`, which the spec change moved to C11.14; C12.11 and H12.1 now name C11.14, and H12.1 names C11.15's `trend` card.
- **Defect** D11.18 — found: Track A · at: Track A build · cause: process · made: Day 11 · catchable: self · the main session's message sending Track A's brief told the implementer to confirm `errors=3` when its tests were seen red; each `subTest` counts its own error, so `seen-red.py` printed `errors=21` (10 + 1 + 10), every one the spec's `No module named 'app.pair_prices'`.
- **Defect** D11.19 — found: track-reviewer · at: Track A diff · cause: process · made: Day 11 · catchable: self · D11.18 as first written, and the PR's draft, said the brief asked for `errors=3`; the brief asks for the import error in each test, and the count was in the message that sent it.
- **Defect** D11.20 — found: track-reviewer · at: Track B brief · cause: process · made: Day 11 · catchable: self · the brief told the implementer to take the gap as `np.log(first / second)` because the future check "multiplies the later closes by 2 and 0.5"; the check compares only the decisions up to the day before the change, so either form passes it. The brief went out with the spec's difference of logs.
- **Defect** D11.21 — found: track-reviewer · at: Track B diff · cause: process · made: Day 11 · catchable: self · the PR's draft said the brief had sent the implementer the log of the ratio; only a draft before the track-reviewer's read had it, and the draft claimed a Defect line in the spec before it was written.
- **Defect** D11.22 — found: track-reviewer · at: Track D brief · cause: process · made: Day 11 · catchable: self · the brief put `TryPassMarkPairsTest` in `tests/test_verdict.py`; the Notes name `tests/test_planted_pairs.py` for it. The brief that went out creates that file and imports `test_verdict` as a module, so discovery does not collect `TryPassMarkTest` a second time.
- **Defect** D11.23 — found: track-reviewer · at: Track D brief · cause: process · made: Day 11 · catchable: self · the brief named the judgment of a run `judge`, the name of `app/planted.py`'s judge, which Track E uses beside it; it went out as `judgment_of`.
- **Defect** D11.24 — found: track-reviewer · at: Track D diff · cause: spec · made: Day 11 · catchable: spec-change PR · C11.10 gives only the bounds of `try-pass-mark dip` (at most 5, at least 95, 30 on average), which the dip trial also meets (3, 100, 74): a `try-pass-mark pairs` that ran the dip trial, counted every trade of a pair or dropped `--limit` would pass its test. C11.8's test of the judgment (Track C) sees the count of pairs; a pin of the pairs lines is the maintainer's to add by a spec change.
- **Defect** D11.25 — found: track-reviewer · at: Track C brief · cause: process · made: Day 11 · catchable: self · the brief read the list of a test's trades with `tests.test_page._parts`, which keeps one row a part, skips `<summary>` and never sees the `<th>`: a test built that way could not count the `short` lines, read `final: <n> trades` or see `Side`. The brief that went out reads it with `tests.test_trades._parts_of` and the header in the raw body.
- **Defect** D11.26 — found: track-reviewer · at: Track C brief · cause: process · made: Day 11 · catchable: self · the brief asked for helpers by kind in `app/ideas.py` without naming the six dip lines Day 5's breaks in force find there (the pass mark, the 30 trades, the luck, the holding, the verdict's call); a dict literal or a reflowed call would have left those breaks without a find. The brief that went out keeps each text, and the implementer counted each once.
- **Defect** D11.27 — found: track-reviewer · at: Track C brief · cause: process · made: Day 11 · catchable: self · the brief compared the final table's `trades` cell with the record's `trades`, an int where the page shows text; it went out as `str(...)`.
- **Defect** D11.28 — found: track-reviewer · at: Track C brief · cause: process · made: Day 11 · catchable: self · the brief said `seen-red.py --expect` showed all five tests red for the reason; it matches once in the whole output. The brief that went out also asks for `errors=5` and the reason at the end of each traceback.
- **Defect** D11.29 — found: track-reviewer · at: Track C brief · cause: process · made: Day 11 · catchable: self · "Judging a pairs idea" labels `trades` `Pairs` in both tables too, and the brief's tests checked the summary's labels only; the brief that went out checks the `<th>` texts of the final and tries tables.
- **Defect** D11.30 — found: self · at: Track C diff · cause: implementation · made: Day 11 · catchable: self · `by_kind.kind` looked up the card's `kind` in a dict without checking it was text: a card whose `kind` is a list raised `TypeError` on its page. It checks for text first. Found in the main session's read of the implementer's diff, before the track-reviewer's.
- **Defect** D11.31 — found: self · at: Track C build · cause: process · made: Day 11 · catchable: self · to see the new tests red on `main`'s code, the main session ran `git checkout main --` after a stash, which switched branches, so the track's commit landed on the local `main`; it was moved to the track's branch and the local `main` set back to `2adfb17` before anything was pushed.
- **Defect** D11.32 — found: track-reviewer · at: Track C diff · cause: implementation · made: Day 11 · catchable: self · the brief's test of C11.7 pinned the one try it made, which is good enough, so no test saw a try fail: `good = True`, or either half of the rule dropped, left every test green. `test_a_try_that_fails` tries 8 pairs with a profit and 337 pairs with a loss, each `failed`, and each half is broken once.
- **Defect** D11.33 — found: track-reviewer · at: Track C diff · cause: implementation · made: Day 11 · catchable: self · D11.30's fix had no test: deleting the check for text left every test green. `test_a_kind_the_page_does_not_know` holds it, broken once.
- **Defect** D11.34 — found: track-reviewer · at: Track C diff · cause: process · made: Day 11 · catchable: self · the main session recorded the seven breaks before the track-reviewer's read of the diff, where CLAUDE.md puts that read before the breaks; the breaks its findings added were recorded after it.
- **Defect** D11.35 — found: track-reviewer · at: Track C diff · cause: process · made: Day 11 · catchable: self · the PR's draft left out the re-take of Day 5's "C05.2 a home inside the repository" report, which the Tracks section gives Track C, and its `Oversized:` line counted added lines only (480 of 532) and the code as about 100 changed lines (182).
- **Defect** D11.36 — found: self · at: Track C diff · cause: implementation · made: Day 11 · catchable: self · `test_the_page_of_a_pairs_idea` was 126 lines, over the limit of 60 for a function; pre-push's "Code size stays within limits" refused it, and its checks moved, unchanged, into five helpers (its breaks report as before).
- **Defect** D11.37 — found: track-reviewer · at: Track E brief · cause: process · made: Day 11 · catchable: self · the brief's `judged` removes the find of Day 6's "the tuned tries not counted" (`counts == [len(TUNED)]`), and neither the brief nor the Tracks section named it; it is recorded again on the line that counts the tries, which occurs once here and at Day 6's close, with Day 6's report unchanged.
- **Defect** D11.38 — found: track-reviewer · at: Track E brief · cause: process · made: Day 11 · catchable: self · the brief removed `test_other_kinds_are_not_built` without listing the break the Tracks section gives Track E, Day 6's edit run on `test_trend_is_not_built`; it is recorded in `day-11.json` as "C11.14 an idea not built yet exits 0".
- **Defect** D11.39 — found: self · at: Track E diff · cause: process · made: Day 11 · catchable: self · the main session recorded the track's breaks before the track-reviewer's read of the diff, as D11.34 did on Track C; the read came after, on the same code.
- **Defect** D11.40 — found: track-reviewer · at: Track E diff · cause: process · made: Day 11 · catchable: self · the PR draft said its breaks were one per check the track adds; three of C11.11's four tests and C11.12's ` are taken away` had none. Four breaks were recorded for them. The draft also counted 258 new test lines where the diff adds 257.
- **Defect** D11.41 — found: CI · at: Track E PR · cause: process · made: Day 11 · catchable: self · the four breaks of C11.11 were recorded on its tests, each of which works out 100 sets (the tuned ones 900 runs), and "A track's breaks replay" was cancelled at its 30 minutes; H11.5 asked for a command that works out few price sets. They are recorded again on commands that run three sets each.
- **Defect** D11.42 — found: self · at: Track E PR · cause: process · made: Day 11 · catchable: self · Day 6's "an idea not built yet exits 0" still ran `test_other_kinds_are_not_built`, which this track removes: the note that a break under a replaced criterion "needs neither" held for the close, not for "A track's breaks replay", which counts C06.9 in force until Day 11 closes. It is pinned at 5bcb605.
- **Defect** D11.43 — found: track-reviewer · at: Track E PR · cause: implementation · made: none · catchable: track-reviewer · #166, the area PR that split the breaks replay to unblock Track E: its parts dealt the Day's own breaks by place in a list each part read for itself, so an edited description could leave a break in no part. Dealt by name now.
- **Defect** D11.44 — found: track-reviewer · at: Track E PR · cause: implementation · made: none · catchable: track-reviewer · #166: the parts' reports were not joined when a part was cancelled at its limit. They are joined whenever a part did not succeed.
- **Defect** D11.45 — found: break on purpose · at: Track E PR · cause: implementation · made: none · catchable: break on purpose · #166: a break that gave parts 2 and up nothing passed every test, and the refusal test was green on `main`. One test added, one made stricter.
- **Defect** D11.46 — found: CI · at: Track E PR · cause: process · made: none · catchable: self · #166: the test that every CI job has a line in the local gates failed on the four parts, and was not among the related tests run. They are named as parts of a check that has one.
- **Defect** D11.47 — found: close · at: close · cause: process · made: Day 11 · catchable: spec-change PR · D11.4 to D11.15, the spec-auditor's findings, were written `found: spec-auditor · at: spec-change PR · catchable: spec-change PR`; `spec-auditor` is not on the `found:` list, and `spec-drift.py` printed each as "not on the list". Retagged at the close as Day 10's are: `found: auditor · at: audit` (D11.15 `at: recheck`) `· catchable: auditor`.
- **Defect** D11.48 — found: rehearsal · at: rehearsal · cause: process · made: Day 11 · catchable: self · Track B (#157) ran its six breaks and printed their `manifest:` lines in its PR body, but never recorded them in `specs/breaks/day-11.json`; the close's "Break lines read as text" failed C11.3 to C11.6 as `new` criteria with no break to replay. Recorded at the close with `break.py --record`, each report the same as #157's.
- **Closed** on 1 Jan 2027 on `260efa0`: 15 of 15 criteria ticked, 13 `new` and 2 `hold`
  (`break-lines.py --spec` read 0 of 0 before, 30 of 30 now, with Track B's six breaks recorded here, D11.48). The tracks wrote D11.18 to D11.42
  into these Notes themselves; D11.43 to D11.46 are carried from #166, the area PR that split the
  breaks replay to unblock Track E, whose lines had no ID. The Verify block ran 26 tests and 32
  tests, `OK` both, and its three commands exited 0, in 11 min 53 s on 8 cores. `git diff --stat
  aa011d9 main` on `tests/test_page.py`, `tests/test_summary.py` and `tests/test_trades.py`
  printed nothing; `tests/test_planted.py` lost `test_other_kinds_are_not_built` only.
- **Departures:** three of C11.11's four tests were not run for seen red, each taking minutes
  (#164); `test_a_kind_the_page_does_not_know` was red on `main` for `cannot import name
  'by_kind'`, not the spec's Red today (#161). D11.4 to D11.15 retagged at the close (D11.47).
- **H11.5, answered:** shard 4 took 1 min 50 s on `main`'s run at `260efa0`, under its 6; shard 2
  5 min 14 s. **Still open:** H11.2 (Day 13), H11.3 and H11.6 (the maintainer's).
- **Not a phase's last close:** Phase 5 runs to Day 13, so no blind relabel here.
