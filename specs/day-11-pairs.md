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
- The page: a pairs idea's fields in its tables and its summary. `app/page.py` has 393 lines
  of 400, so the choice of fields by kind goes in a file of its own.
- `planted/`: three pairs strategies that cheat.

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
| C | | the kind `pairs` in the idea workflow: C11.7–C11.9 |
| D | | the pass mark tried for pairs with the app's own code: C11.10 |
| E | | the planted pairs ideas: C11.11–C11.13 |

Track D may stop the Day: see "Stopping point" in the Notes.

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
105.00. On day 4 the gap is 1.15 deviations above its average: `AAA` is sold short and `BBB`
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
  start); its line holds `profit` and `profit_costs_doubled`, and no `holding`;
- the card's pass mark reads `good enough with 30 pairs or more and a profit after costs on the
  older prices`;
- on the page, a try's row and the final table show `profit` where a dip idea's show
  `above_holding`, the final table `profit_costs_doubled` too and no `holding`; the summary
  labels them `Profit after costs` and `Profit, costs doubled`.

The limit for luck is the one of every kind: a pairs idea that opens the newer prices after one
other idea gets 0.025.

**The planted pairs ideas.** As Day 6's for dip, each set in a home of its own:

| Idea | Prices | Sets | Right answer |
|---|---|---|---|
| worthless | `invent_pairs(seed, "random")`, seeds 1000–1099 | 100 | not a pass in at least 95 |
| tuned: `days` 30, 60, 90 × `wide` 1.5, 2.0, 2.5, the best try that is good enough locked | the same | 100 | not a pass in at least 95 |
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
- [ ] C11.1 **new** — For seeds 1 to 5 and both kinds, `invent_pairs` gives the same closes as
      `prices()` in `checks/pairs_prices.py`, every one of them, and the days and shares of
      `invent`; the second share of each pair equals `invent(seed, "random")`'s. A kind `dip`
      raises `kind must be random or good, not 'dip'`. Red today: there is no
      `app/pair_prices.py`.
      Test: `PairPricesTest.test_same_as_the_reference` and `PairPricesTest.test_other_kinds`
      Plan: P07 "on invented prices that fit it"
- [ ] C11.2 **new** — The effect is in the `good` prices and not in the `random` ones: worked
      out from the closes of the ten pairs together (`half_life` in `checks/pairs_prices.py`),
      the gaps of `good` halve in 18 to 24 days for each of seeds 1 to 5 (21.2, 20.4, 21.3, 21.1
      and 20.7 when this was written), and those of `random` in more than 1,000 days or not at
      all. Red today: there is no `app/pair_prices.py`.
      Test: `PairPricesTest.test_the_gap_comes_back_or_does_not`
      Plan: P07 "on invented prices that fit it"
- [ ] C11.3 **new** — On the eight days of the hand pair, `strategies/pairs.py` with `days` 3
      and `wide` 1.0 decides: on day 4, `short` for `AAA` and `buy` for `BBB`, and no `buy` for
      `AAA` or `short` for `BBB`; on day 6, `cover` for `AAA` and `sell` for `BBB`; nothing on
      days 1 and 2, and on day 3, where the gap equals its average, `sell` and `cover` for both
      shares and no `buy` or `short`. With three shares it raises `pairs needs an even number of shares, not 3`.
      Red today: there is no `strategies/pairs.py`.
      Test: `PairsRuleTest.test_dear_and_cheap` and `PairsRuleTest.test_an_odd_number_of_shares`
      Plan: P52 "buy the cheap one and sell the dear one for the same amount";
      P53 "more than 2 standard deviations from the average of the last 60 days"
- [ ] C11.4 **new** — `run` on the hand pair gives the two trades of the table, each field to
      the cent, both `decided` 2024-01-05, opened on 2024-01-08 and closed on 2024-01-10, and
      the profit 41.35. Red today: there is no `strategies/pairs.py`.
      Test: `PairsRuleTest.test_the_hand_pair`
      Plan: P58 "Both shares are booked"; P53 "the trade closes when the gap is back at that average"
- [ ] C11.5 **new** — On `invent_pairs(1, "good")` with the settings of `plan.md`, every trade
      of `strategies/pairs.py` has its partner: for each short sale there is one trade of the
      other share of its pair with `side` `long`, the same `decided` and the same two days of
      opening and closing, and no trade is without one; every `amount` of a long and every
      `proceeds` of a short is 1,000.00. Red today: there is no `strategies/pairs.py`.
      Test: `PairsRuleTest.test_both_shares_are_traded`
      Plan: P55 "only one of the two shares was traded"; P58 "Both shares are booked"
- [ ] C11.6 **new** — A pair whose closes are 2,500.00 and 3.00 trades 0.4 of the one share and
      333.33… of the other, 1,000.00 each: no number of shares is rounded to a whole. `load`
      takes `strategies/pairs.py` (it imports `numpy` only), and `uses_the_future` gives `None`
      for it on `invent_pairs(seed, "random")`, seeds 1 to 3. Red today: there is no
      `strategies/pairs.py`.
      Test: `PairsRuleTest.test_part_shares` and `PairsRuleTest.test_it_reads_no_future`
      Plan: P52 "for the same amount"; P47 "each a strategy file in the same tester"
- [ ] C11.7 **new** — `propose` takes a card of the kind `pairs`, and the card's pass mark reads
      `good enough with 30 pairs or more and a profit after costs on the older prices`. A try
      of it on the older prices of `invent_pairs(5000, "good")` records `trades` as the number
      of its short sales, `profit` as the run's, no `above_holding`, and `good enough` or
      `failed` by the rule above. Red today: `propose` raises `kind "pairs" is not built yet`.
      Test: `PairsIdeaTest.test_a_try_counts_pairs_and_profit`
      Plan: P47 "two more kinds of idea"; P33 "At least 30 trades, a profit after costs"
- [ ] C11.8 **new** — The final test of a locked pairs idea records `verdict`, `trades`,
      `profit`, `profit_costs_doubled`, `luck` and `limit`, and no `holding`: `profit` equals
      the run's on the newer prices, `luck` equals `luck` of the daily changes of its value, and
      `verdict` equals `verdict` of those five. In a home where a dip idea opened the newer
      prices first, its `limit` is 0.025. Red today: `propose` raises
      `kind "pairs" is not built yet`.
      Test: `PairsIdeaTest.test_the_final_test` and `PairsIdeaTest.test_one_limit_for_every_kind`
      Plan: P38 "the limit for luck gets stricter with each one, whatever its kind";
      P33 "still a profit with costs doubled"
- [ ] C11.9 **new** — The page of a pairs idea with a verdict shows `profit` and
      `profit_costs_doubled` in its final table and `profit` in each try's row, each the record's
      text, and no `above_holding` or `holding`; its summary's cards read `Profit after costs` and `Profit, costs doubled`.
      A dip idea's page in the same home is as before. Red today: no pairs idea can be
      proposed.
      Test: `PairsIdeaTest.test_the_page_of_a_pairs_idea`
      Plan: P21 "Every number on it matches the record"
- [ ] C11.10 **new** — `python -m app try-pass-mark pairs` prints one line for `worthless`
      (`invent_pairs`, `random`, seeds 1000–1099) and one for `good` (`good`, seeds 5000–5099)
      in the words of `try-pass-mark dip`, counting pairs as trades, and exits 0: the worthless
      idea passes in at most 5 sets of 100, the good one in at least 95, with 30 pairs or more
      on average. Red today: `try-pass-mark` knows `dip` only, and exits 2.
      Test: `TryPassMarkPairsTest.test_the_pass_mark_holds_for_pairs`
      Plan: P49 "Each has its own planted ideas, worthless, tuned, good and cheating, and gets them right"
- [ ] C11.11 **new** — Of 100 sets each: the planted worthless pairs idea is not a pass in at
      least 95, the tuned one counts 9 tries a set and is not a pass in at least 95, and the
      good one is a pass in at least 95. Red today: there is no `app/planted_pairs.py`.
      Test: `PlantedPairsTest.test_worthless_does_not_pass`, `PlantedPairsTest.test_tuned_does_not_pass`,
      `PlantedPairsTest.test_tuned_counts_9_tries` and `PlantedPairsTest.test_good_passes`
      Plan: P49 "Each has its own planted ideas, worthless, tuned, good and cheating, and gets them right";
      P07 "Each kind of idea (dip, pairs, trend) gets its own five"
- [ ] C11.12 **new** — Each of the three planted pairs cheats is refused on its first try, with
      a reason that starts `used the future: the decision to `; `pairs_whole_history.py`'s and
      `pairs_ahead.py`'s end ` are taken away`, the check Day 10 added. A pairs idea whose
      strategy file is edited after its lock is refused at the final test with the reason Day
      6's changed idea gets. Red today: there is no `app/planted_pairs.py`.
      Test: `PlantedPairsTest.test_the_three_cheats_are_refused` and
      `PlantedPairsTest.test_changed_after_its_lock_is_refused`
      Plan: P49 "Each has its own planted ideas, worthless, tuned, good and cheating, and gets them right";
      P40 "become extra planted cheats"
- [ ] C11.13 **new** — `python -m app planted pairs` prints seven lines, one an idea, in the
      words of `planted dip`, and exits 0; with one answer made wrong it exits 1.
      `planted trend` prints `kind "trend" is not built yet` and exits 1. Red today:
      `planted pairs` prints `kind "pairs" is not built yet` and exits 1.
      Test: `PlantedPairsCommandTest.test_seven_lines`, `PlantedPairsCommandTest.test_a_wrong_answer_fails_the_command`
      and `PlantedPairsCommandTest.test_trend_is_not_built`
      Replaces: C06.9 — was: `python -m app planted pairs` and `planted trend` print `kind "pairs" is not built yet`, or `"trend"`, and exit 1
      Plan: P07 "Each kind of idea (dip, pairs, trend) gets its own five"

## Verify
```bash
python -m unittest tests.test_pair_prices tests.test_pairs_rule tests.test_pairs_idea tests.test_planted_pairs
python -m checks.pairs_prices
python -m app try-pass-mark pairs
python -m app planted pairs
```

## Notes
- **Provisional.** Written on 31 Dec 2026 with Days 9, 10, 12 and 13, before Day 10's short
  sale exists. Not read by the spec-auditor: it reads this spec at the start of the Day.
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
- **Hand-off** H11.5 → Day 11's spec-auditor and its tracks: which CI job runs the slow tests. The
  maintainer's decision of 31 Dec 2026: a test job keeps its 8 minutes, and one job is added, shard 4.
  The tests of C11.10 and C11.11 are named under 4 in `SLOW` in `tests/shards.py`, those that share
  one set of runs together. If shard 4 passes 6 minutes on a pull request, move a group to the
  shortest other shard; the limit does not move. "A track's breaks replay" stops at 30 minutes, and
  Day 6's took up to 24: record a break of these tests on a command that works out few price sets.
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
