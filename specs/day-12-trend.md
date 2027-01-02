# Day 12 — Trend: the MACD rule, its invented prices and its planted ideas

**Phase:** 5 · **Depends on:** Day 11 · **Expected PRs:** 6

## Goal
A trend idea goes through the idea workflow as a strategy file: it buys when the MACD line
crosses above its signal line and sells when it crosses below, is counted against holding as a
dip idea is, and its planted ideas, worthless, tuned, good, cheating and changed after the lock,
get the right answers.

## In scope
- `app/trend_prices.py`: `invent_trend(seed)`, invented prices whose direction turns.
- `strategies/macd.py`: the rule of `plan.md`.
- `app/ideas.py`: the kind `trend`, judged as `dip` is.
- `app/__main__.py`: `try-pass-mark trend` and `planted trend`, each a few lines that call
  another file: `app/__main__.py` holds 382 of its 400 lines. The trend trial of
  `try-pass-mark` lives in `app/trend_judgment.py` (`trial`, as `pairs_judgment.trial` is for
  pairs, a Track C file); the planted ideas in `app/planted_trend.py`.
- `app/planted.py`: a rule in words for `trend` in `RULES`, which a planted trend card needs
  (`_card` reads `RULES[kind]`).
- `planted/`: three trend strategies that cheat.
- Tests edited: `tests/test_ideas.py` (C12.12, Track C), `tests/test_planted_pairs.py`, whose
  `PlantedPairsCommandTest.test_trend_is_not_built` Track D removes (C12.11 replaces C11.14), and
  `tests/shards.py`, where Tracks C (C12.8) and D (C12.9) name their slow tests (H12.4).

## Out of scope
- Other trend rules on closes (two averages crossing, a close above the highest of the last 60):
  each is a new idea, and every idea that opens the newer prices halves the limit for luck — a
  later idea card.
- A drawing of the MACD line under the price — after Day 13's second panel, if wanted.
- A real trend idea on real prices: the maintainer's, after this Day (H12.2).

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | the invented trend prices: C12.1, C12.2 |
| B | | the rule as a strategy file: C12.3–C12.6 |
| C | | the kind `trend`, and the pass mark tried with the app's own code: C12.7, C12.8, C12.12 |
| D | | the planted trend ideas: C12.9–C12.11 |

Before its PR, each of Tracks C and D runs every break in force on the files it edits, and
re-records or retires each whose find or report changed (`specs/README.md`, "Re-record"); its PR
names them. Three breaks in force and one record kept in step are known; others in the code the
tracks edit (Day 6's `MARK = 95` and `return 0 if all_right else 1`, Day 11's C11.13 finds in
`app/planted.py`, Day 4's C04.9 and C04.10 in `_try_pass_mark`) keep their finds if their lines
are not copied a second time:

- Track C: Day 11's "C11.15 the kind trend built" finds `KINDS = ("dip", "pairs")`, which Track
  C rewrites; C12.12 replaces C11.15, and its break builds `news` instead.
- Track C, a record kept in step (C05.2 is replaced, but its replay at Day 5's close must not
  write into the repository): Day 5's "C05.2 a home inside the repository" keeps its find, but once the home's case
  proposes a `news` card its report becomes `'kind "news" is not built yet' != ...`: Track C
  re-takes its report in `day-05.json` and the matching `broken:` line of
  `specs/day-05-the-idea-workflow.md`. Left on `trend`, its replay writes `no-such-home/` into the
  repository (D11.6).
- Track C: Day 4's "a kind other than dip accepted" finds `trial.add_argument("kind", choices=(`,
  which still matches once `trend` is a choice; Track C runs it again and re-takes its report if
  it changed.
- Track D: Day 11's "C11.14 an idea not built yet exits 0" finds the `kind "{args.kind}" is not
  built yet` lines of `_planted_command`, which Track D removes with the test it runs. Under a
  replaced criterion a break needs neither a re-record nor a retire (`specs/README.md`), as
  C11.15's does not; but "A track's breaks replay" counts C11.14 in force until Day 12 closes
  (D11.42), so Track D pins it to a commit before its change, as Day 11 pinned Day 6's.

## The rules, exactly

**The prices.** `invent_trend(seed)` gives a `Prices` of the twenty shares and 2,869 days of
`invent`, with the closes of `prices(seed, "trend")` in `checks/pass_mark_trend.py`: the daily
movement of `invent(seed, "random")`, where the 0.04% every share gains a day becomes 0.4% up for
40 days, then 0.4% down for 40, and again, each share starting at its own day of the 80. The
worthless prices of a trend idea are `invent(seed, "random")`.

**The rule.** `strategies/macd.py`, `SETTINGS = {"fast": 12, "slow": 26, "signal": 9}`.

- An average of `n` days has its first value on the `n`-th day, the plain average of the first
  `n` closes; each later value is the one before plus 2 ÷ (`n` + 1) of the close's distance
  from it.
- The MACD line is the `fast` average minus the `slow` one: first on day 26, and above zero on
  prices that rise.
- The signal line is the average of `signal` days of the MACD line, started the same way on the
  line's own first 9 values: first on day 34.
- `buy` says yes on a day the line is above the signal line when it was at or below it the day
  before; `sell` on a day it is below when it was at or above. A state is not a crossing: a day
  after an exit with the line still above decides nothing. Neither says yes before day 35.

`indicators` gives `macd` and `signal`. The file has no `short` and no `cover`.

**By hand.** On closes 100.00, 101.00, 102.00, … the 12-day average trails the close by 5.50 and
the 26-day one by 12.50, so the MACD line is 7.00 on every day from the 26th, and −7.00 on closes
that fall by 1.00 a day. On 60 days rising from 100.00 to 159.00, 60 falling from 158.00 to
99.00 and 60 rising from 100.00 to 159.00, the line is 6.84 on day 61 with the signal line at
6.97: the rule's only decisions are to sell on day 61 and to buy on day 121.

**Judging a trend idea.** As a dip idea in every step: its profit is what it made above holding
the same shares, and its record and page hold the fields a dip idea's hold.

**The planted trend ideas.** As Day 6's for dip, each set in a home of its own:

| Idea | Prices | Sets | Right answer |
|---|---|---|---|
| worthless | `invent(seed, "random")`, seeds 1000–1099 | 100 | not a pass in at least 95 |
| tuned: `fast` 8, 12, 16 × `slow` 20, 26, 32 × `signal` 6, 9, 12, the best try locked if it is good enough, as Day 6's `_best` | the same | 100 | not a pass in at least 95 |
| good | `invent_trend(seed)`, seeds 5000–5099 | 100 | pass in at least 95 |
| cheating: `planted/macd_a_day_early.py`, `planted/macd_whole_history.py`, `planted/trend_tomorrow.py` | seed 1, `random` | 1 each | refused, with the reason |
| changed after its lock | `invent_trend(5000)` | 1 | refused, with the reason |

`macd_a_day_early.py` works the rule out on each next day's close; `macd_whole_history.py` buys
when the line less the signal line, less the average of that difference over every day, crosses
above zero; `trend_tomorrow.py` keeps the next day's change as an indicator and buys when it is
above zero. `python -m app planted trend` prints seven lines and exits 0 only if each is right.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [x] C12.1 **new** — For seeds 1 to 5, `invent_trend` gives the same closes as
      `prices(seed, "trend")` in `checks/pass_mark_trend.py`, every one of them, with the days
      and shares of `invent`; for seed 1, `S01` starts at 98.53 and no close of the set is under
      14.03. Red today: there is no `app/trend_prices.py`.
      Test: `TrendPricesTest.test_same_as_the_reference` and `TrendPricesTest.test_seed_1`
      Plan: P07 "on invented prices that fit it"
      Evidence: `TrendPricesTest.test_same_as_the_reference` and `TrendPricesTest.test_seed_1` (#181), seen red first on `main`'s code (`FAILED (errors=7)`: there is no `app/trend_prices.py`).
      broken: C12.1 the stretch of 41 days → AssertionError: False is not true
      broken: C12.1 the closes from 99.00 → AssertionError: 97.54 != 98.53
      broken: C12.1 no share in falls → AssertionError: False is not true
- [x] C12.2 **new** — The direction is in the prices: for seed 1 and each share, the average
      daily change over the days of its rising stretches is above 0.2% and over the days of its
      falling ones under −0.2%, the stretches worked out in the test from the seed as the
      reference works them out; for `invent(1, "random")` and the same days, each is between
      −0.2% and 0.2%. Red today: there is no `app/trend_prices.py`.
      Test: `TrendPricesTest.test_the_direction_turns`
      Plan: P07 "on invented prices that fit it"
      Evidence: `TrendPricesTest.test_the_direction_turns` (#181), seen red first with C12.1's (there is no `app/trend_prices.py`).
      broken: C12.2 a drift of 0.1% → AssertionError: 0.0011 not greater than 0.002
- [x] C12.3 **new** — On closes rising by 1.00 a day from 100.00, `strategies/macd.py`'s `macd`
      has no value on the first 25 days and is 7.00 on days 26, 40 and 60, to four decimals;
      its `signal` has no value before day 34; on closes falling by 1.00 a day from 158.00,
      `macd` is −7.00 on days 26 and 60. Red today: there is no `strategies/macd.py`.
      Test: `MacdTest.test_the_line_and_its_sign` and `MacdTest.test_the_first_days`
      Plan: P54 "the MACD line (12 and 26 days)"; P09 "Every number comes from tested code"
      Evidence: `MacdTest.test_the_line_and_its_sign` and `MacdTest.test_the_first_days` (#182), seen red first on `main`'s code (`AssertionError: False is not true : there is no strategies/macd.py`).
      broken: C12.3 the slow average less the fast → AssertionError: 7.0 != -7.0 within 4 places (14.0 difference)
      broken: C12.3 the signal started a day late → AssertionError: 35 != 34
- [x] C12.4 **new** — On the 180 days of "By hand", `macd` is 6.84 and `signal` 6.97 on day 61,
      to two decimals, `sell` says yes on day 61 only and `buy` on day 121 only. On 60 days at
      50.00 neither says yes. Red today: there is no `strategies/macd.py`.
      Test: `MacdTest.test_a_crossing_not_a_state` and `MacdTest.test_flat_prices`
      Plan: P54 "crosses above its signal line (9 days). Sell when it crosses below."
      Evidence: `MacdTest.test_a_crossing_not_a_state` and `MacdTest.test_flat_prices` (#182), seen red first with C12.3's (`there is no strategies/macd.py`).
      broken: C12.4 buy after below only, not at → AssertionError: Lists differ: [] != [61]
      broken: C12.4 sell on a state → AssertionError: '60 days, 61 to 120' != [61]
- [x] C12.5 **new** — For seeds 1 to 3, on `invent(seed, "random")` and on `invent_trend(seed)`,
      `strategies/macd.py`'s buy and sell decisions are those of `buy` and `sell` in
      `checks/pass_mark_trend.py`, for every share and day, with the settings of `plan.md` and
      with `fast` 8, `slow` 32, `signal` 6. Red today: there is no `strategies/macd.py`.
      Test: `MacdTest.test_same_decisions_as_the_reference`
      Plan: P54 "Buy when the MACD line (12 and 26 days) crosses above its signal line (9 days)."
      Evidence: `MacdTest.test_same_decisions_as_the_reference` (#182), seen red first with C12.3's (`there is no strategies/macd.py`).
      broken: C12.5 slow fixed at 26 → AssertionError: False is not true : buy differs from the reference
- [x] C12.6 **new** — `load` takes `strategies/macd.py` (it imports `numpy` only; `short` and
      `cover` are `None`); `run` with it gives 2,385 trades on `invent(1, "random")` and 1,505
      on `invent_trend(1)`, and 451 and 313 with `first` 2024-11-01; `uses_the_future` gives
      `None` for it on both sets; and Verify's `git diff --stat 10b85ef HEAD` on the tester,
      `app/future.py` and `app/strategy.py` prints nothing. Red today: there is no
      `strategies/macd.py`.
      Test: `MacdTest.test_it_runs_in_the_same_tester` and `MacdTest.test_it_reads_no_future`
      Plan: P47 "each a strategy file in the same tester"; P25 "adding one does not change the tester"
      Evidence: `MacdTest.test_it_runs_in_the_same_tester` and `MacdTest.test_it_reads_no_future` (#182), seen red first with C12.3's (`there is no strategies/macd.py`); Verify's `git diff --stat 10b85ef HEAD` on the three files printed nothing on this branch.
      broken: C12.6 math imported → AssertionError: Lists differ: ['math', 'numpy'] != ['numpy']
      broken: C12.6 buy a day early → AssertionError: 'used the future: the decision to buy S05 on 2017-08-23 changes when later prices are doubled' is not None
- [x] C12.7 **new** — `propose` takes a card of the kind `trend`; a try of it on the older
      prices and its final test record the fields a dip idea's record (`above_holding`, and at
      the final test `above_holding_costs_doubled`, `holding`, `luck`, `limit`), worked out as
      Day 5 works them out for `dip`; in a home where a dip idea and a pairs idea opened the
      newer prices before it, its `limit` is 0.0125. Red today: `propose` raises `kind "trend" is not built yet`.
      Test: `TrendIdeaTest.test_judged_as_a_dip_idea` and `TrendIdeaTest.test_the_third_idea`
      Plan: P36 "Their profit is counted as what the idea made minus what holding the same shares would have made";
      P38 "the limit for luck gets stricter with each one, whatever its kind"
      Evidence: `TrendIdeaTest.test_judged_as_a_dip_idea` and `TrendIdeaTest.test_the_third_idea` (#183), seen red first on `main`'s code (`FAILED (errors=2)`, both in `propose` with `kind "trend" is not built yet`).
      broken: C12.7 a trend idea judged as a pairs idea → AssertionError: False is not true : the verdict's trades differ
      broken: C12.7 the limit halved once at most → AssertionError: False is not true : the trend limit is not 0.0125
- [x] C12.8 **new** — `python -m app try-pass-mark trend` prints one line for `worthless`
      (`invent(seed, "random")`, seeds 1000–1099) and one for `good` (`invent_trend`, seeds
      5000–5099) in the words of `try-pass-mark dip`, and exits 0: the worthless idea passes in
      at most 5 sets of 100, the good one in at least 95, with 30 trades or more on average.
      The trial of 31 Dec 2026 gave pass 0, fail 80, not enough evidence 20 and 462 trades for
      worthless, and pass 100 and 303 trades for good. Red today: `try-pass-mark` knows `dip`
      and `pairs` only, and exits 2.
      Test: `TryPassMarkTrendTest.test_the_pass_mark_holds_for_trend`
      Plan: P49 "Each has its own planted ideas, worthless, tuned, good and cheating, and gets them right"
      Evidence: `TryPassMarkTrendTest.test_the_pass_mark_holds_for_trend` (#183, shard 3), seen red first on `main`'s code (`AssertionError: try-pass-mark knows dip and pairs only: it exits 2 on trend`); Verify's `try-pass-mark trend` on this branch: `worthless: pass 0, fail 80, not enough evidence 20 of 100; 463 trades on average`, `good: pass 100, fail 0, not enough evidence 0 of 100; 304 trades on average`, exit 0 (463 and 304, not the spec's 462 and 303, D12.17).
      broken: C12.8 one set a line → AssertionError: 1 not greater than or equal to 95
- [x] C12.9 **new** — Of 100 sets each: the planted worthless trend idea is not a pass in at
      least 95, the tuned one counts 27 tries a set and is not a pass in at least 95, and the
      good one is a pass in at least 95. In at least one of the tuned idea's 100 sets a try is
      good enough and the newer prices are opened (7 of 100 in the trial), so its answer is the
      split's and not only the older prices'. Red today: there is no `app/planted_trend.py`.
      Test: `PlantedTrendTest.test_worthless_does_not_pass`, `PlantedTrendTest.test_tuned_does_not_pass`,
      `PlantedTrendTest.test_tuning_reaches_the_newer_prices` and `PlantedTrendTest.test_good_passes`
      Plan: P49 "Each has its own planted ideas, worthless, tuned, good and cheating, and gets them right";
      P07 "Each kind of idea (dip, pairs, trend) gets its own five"
      Evidence: the four `PlantedTrendTest` tests of its Test line (#184; the two tuned ones in shard 1, the others in shard 3), seen red first on `main`'s code with C12.10's and C12.11's (`FAILED (errors=10)`: there is no `app/planted_trend.py`). Verify's `planted trend` on this branch: `worthless: not a pass in 100 of 100 (2 reached the newer prices)`, `tuned: not a pass in 100 of 100 (7 reached the newer prices, 27 tries each)`, `good: pass in 100 of 100`.
      broken: C12.9 one set of each → AssertionError: 1 not greater than or equal to 95 : tuned sets not a pass
- [x] C12.10 **new** — Each of the three planted trend cheats is refused on its first try, with
      a reason that starts `used the future: the decision to `; a trend idea whose strategy file
      is edited after its lock is refused at the final test with the reason Day 6's changed idea
      gets. Red today: there is no `app/planted_trend.py`.
      Test: `PlantedTrendTest.test_the_three_cheats_are_refused` and
      `PlantedTrendTest.test_changed_after_its_lock_is_refused`
      Plan: P49 "Each has its own planted ideas, worthless, tuned, good and cheating, and gets them right";
      P40 "become extra planted cheats"
      Evidence: `PlantedTrendTest.test_the_three_cheats_are_refused` and `PlantedTrendTest.test_changed_after_its_lock_is_refused` (#184), seen red first with C12.9's (`FAILED (errors=10)`). Verify's `planted trend` on this branch: the three cheats `refused: used the future`, the changed idea `refused: changed after it was locked`.
      broken: C12.10 a day early honest → AssertionError: 'not locked' != 'refused'
      broken: C12.10 the whole history's average left out → AssertionError: 'not locked' != 'refused'
      broken: C12.10 tomorrow's change kept on today → AssertionError: 'not locked' != 'refused'
      broken: C12.10 the copy not edited after its lock → AssertionError: 'pass' != 'refused'
- [x] C12.11 **new** — `python -m app planted trend` prints seven lines, one an idea, in the
      words of `planted dip`, and exits 0; with one answer made wrong it exits 1 and exactly one
      line starts `WRONG: `. Both tests call the command in the test's own process with
      `app.planted_trend.run_trend` replaced by a stand-in (`mock.patch`, without
      `create=True`), as C11.13 does, so neither works out the 300 sets and neither is in `SLOW`.
      Red today: `planted trend` prints `kind "trend" is not built yet` and exits 1, and the
      stand-in fails with `AttributeError: module 'app' has no attribute 'planted_trend'`. Track D removes `test_trend_is_not_built` from
      `tests/test_planted_pairs.py` and the not-built branch of `_planted_command`: no kind is
      left unbuilt there.
      Test: `PlantedTrendCommandTest.test_seven_lines` and `PlantedTrendCommandTest.test_a_wrong_answer_fails_the_command`
      Replaces: C11.14 — was: `planted trend` prints `kind "trend" is not built yet` and exits 1
      Plan: P07 "Each kind of idea (dip, pairs, trend) gets its own five"
      Evidence: `PlantedTrendCommandTest.test_seven_lines` and `PlantedTrendCommandTest.test_a_wrong_answer_fails_the_command` (#184), seen red first with C12.9's (`FAILED (errors=10)`); `test_trend_is_not_built` and the not-built branch of `_planted_command` removed there, and C11.14's break pinned at 5ea7330. Verify's `planted trend` on this branch: seven lines, exit 0.
      broken: C12.11 the trend judge counting 26 tries → AssertionError: False is not true : line 2: WRONG: tuned: not a pass in 100 of 100 (7 reached the newer
- [x] C12.12 **hold** — `propose` refuses, with the lines `test_propose_refuses` holds today and
      no line added to the record, the six cards it refuses today other than the kind `trend`
      (no reason, capital letters in a name, settings not the strategy's, a strategy that imports
      `os`, a name that is not text, a name proposed twice) and a home inside the repository; and
      a card of the kind `news`, invented because no planned kind is left unbuilt, with
      `kind "news" is not built yet`. The home's case proposes a `news` card, so that without the
      home's check nothing is written in the repository. Broken once: `KINDS` with `news` added.
      Track C edits `CardTest.test_propose_refuses`, whose case 2 and home's case are `trend`
      today, in the same commit as `trend` joins `KINDS`.
      Test: `CardTest.test_propose_refuses`
      Replaces: C11.15 — was: `propose` refuses a card of the kind `trend` with `kind "trend" is not built yet`
      Plan: P18 "Idea card"; P12 "the results of real ideas"
      Evidence: `CardTest.test_propose_refuses` (#183, edited in the commit that adds `trend` to `KINDS`), green in Verify on this branch; C11.15's break pinned at 39982e3 (D12.18).
      broken: C12.12 the kind news built → AssertionError: ValueError not raised

## Verify
```bash
python -m unittest tests.test_trend_prices tests.test_macd tests.test_trend_idea tests.test_planted_trend
python -m unittest tests.test_ideas tests.test_planted_pairs
git diff --stat 10b85ef HEAD -- app/tester.py app/future.py app/strategy.py   # nothing
python -m checks.pass_mark_trend
python -m app try-pass-mark trend
python -m app planted trend
```

## Notes
- Written on 31 Dec 2026 with Days 9 to 11 and 13; read by the spec-auditor on 1 Jan 2027, and
  its findings fixed in the spec-change PR (D12.3 to D12.7).
- Picks up H06.2 (the planted ideas of trend).
- **Tried while writing:** `python -m checks.pass_mark_trend`, with the app's tester and verdict
  as they are on `main` at `9c04cc3` and a MACD and trending prices of its own, on 100 sets
  each: worthless, pass 0, fail 80, not enough evidence 20; tuned over 27 settings, pass 0, a
  fail in the 7 sets where a try was good enough, and 93 sets where none was; good, pass 100.
  About 460 trades in a final test on worthless prices and 300 on good ones.
- **What the trial showed about "good" trend prices.** The rule is a crossing of the line and
  its signal line, which is where the trend's speed changes, not where the trend is. On prices
  that keep one direction for about 120 days it made no more than holding: of 30 sets, 22 to 24
  failed, with a drift of 0.2%, 0.3% and 0.4% a day alike. It earns at the turns, so the good
  prices turn every 40 days. That is a statement about the invented prices, and
  `plan.md`'s last answer under "What can go wrong" covers it: the planted ideas test the
  workflow, not the market.
- **Decided here, not in `plan.md`:** each average starts as a plain average of its first days
  (the notebooks start theirs three ways); the line is the fast average minus the slow one (one
  notebook has the reverse); a crossing, not a state; the tuned idea's 27 settings.
- The settings 12, 26 and 9 are the textbook's. The tuned idea searches around them, as the
  notebooks search a grid and keep the best.
- A trend idea's fields are a dip idea's, so Day 9's summary and the page's tables need no
  change for it.
- **Hand-off** H12.1 → Day 12's spec-auditor: what reading did not settle. Whether `KINDS` in
  `app/ideas.py` and Day 11's judging by kind leave `trend` on the `dip` path with no change but
  the name; and whether a Day 5 or Day 11 test uses `trend` as its kind that is not built
  (C11.14 does, and C12.11 replaces it; C11.15 refuses a `trend` card in `test_propose_refuses`,
  and Day 12 replaces it too). Settled by the spec-auditor on 1 Jan 2027, by trying: in a scratch
  copy with `trend` in `KINDS` and a MACD copied from the reference, a trend idea went through
  propose, approve, try, lock and final with the fields of a dip idea, and its page rendered. No
  criterion replaced C11.15 then; C12.12 does (D12.3).
- **Hand-off** H12.2 → the maintainer: propose the real trend idea, MACD on the twenty shares.
  It opens the newer prices after BBRSI and the pairs idea, so its limit is 1.25%.
- **Hand-off** H12.3 → the maintainer: `plan.md`'s "The MACD lesson gives the first real trend
  idea" rests on a notebook that draws MACD and makes no trade (the note, "Day 12").
- **Hand-off** H12.4 → Day 12's spec-auditor and its tracks: which CI job runs the slow tests, as
  H11.5 decides it. The tests of C12.8 and C12.9, but the two tuned ones (below), are named under 3 in `SLOW` in `tests/shards.py`,
  which has room (79 seconds on 31 Dec 2026), those that share one set of runs together; 4 is Day 11's. If
  shard 3 passes 6 minutes on a pull request, move a group to the shortest other shard; the 8-minute
  limit does not move. The tuned idea's 27 tries are the longest: Day 6's take most of shard 2.
  Measured on 1 Jan 2027 (the spec-auditor, and `main`'s run 53132270075): shards 1 to 4 took
  107, 206, 96 and 163 s; locally one tuned trend set takes 7.0 s against 6.4 s for one of Day
  6's tuned dip sets, whose 100 take most of shard 2's 206 s, so on CI the tuned trend group adds
  about 225 s, the worthless and good groups about 60 s and `try-pass-mark trend` about 20 s. All in
  shard 3 is about 400 s, past the 6 minutes; in shard 4 the tuned group alone is about 390 s.
  So the two tuned trend tests, `test_tuned_does_not_pass` and
  `test_tuning_reaches_the_newer_prices`, which share the 100 tuned sets, are named in no shard
  and run in shard 1 (about 330 s), the others
  under 3 (about 180 s), and the PR of each of Tracks C and D gives the shard times of its CI
  run. A fifth shard is the maintainer's to decide, as the fourth was under H11.5 (D12.6).
  Record a break of these tests on a command that works out few price sets.
- The new tests' files: `tests/test_trend_prices.py`, `tests/test_macd.py`,
  `tests/test_trend_idea.py`, and `tests/test_planted_trend.py` for `TryPassMarkTrendTest`,
  `PlantedTrendTest` and `PlantedTrendCommandTest`. Edited: `tests/test_ideas.py` (C12.12) and
  `tests/test_planted_pairs.py` (the removal of `test_trend_is_not_built`, C12.11).
- For the close: H10.2 asks the maintainer, after Day 12, whether the doubling check of
  Day 3 is still needed beside the cut-off, once the pairs and trend cheats have run.
- **Defect** D12.1 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 12 · catchable: spec-change PR · `checks/pass_mark_trend.py` said Day 12 builds `invent(seed, "trend")`;
  this spec builds `invent_trend(seed)`, and `invent` refuses that kind.
- **Defect** D12.2 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 12 · catchable: spec-change PR · Verify ran no test file for C12.8 to C12.11.
- **Defect** D12.3 — found: auditor · at: audit · cause: spec · made: Day 12 · catchable: auditor · with `trend` in `KINDS`, C11.15's `test_propose_refuses` goes red (case 2, `ValueError not raised`) and no criterion replaced it; H12.1 said Day 12 would. C12.12 replaces it with an invented unbuilt kind, `news`.
- **Defect** D12.4 — found: auditor · at: audit · cause: spec · made: Day 12 · catchable: auditor · with `trend` built, Day 5's recorded break of the home's check replayed wrote `no-such-home/` into the repository (D11.6 again). C12.12's home case proposes `news`, and Track C re-takes the break's report.
- **Defect** D12.5 — found: auditor · at: audit · cause: spec · made: Day 12 · catchable: auditor · the Tracks named none of the four recorded breaks whose find or report the Day changes (as D11.7 on Day 11); `test_trend_is_not_built`'s removal, `RULES` in `app/planted.py` and the 382 lines of `app/__main__.py` were unsaid.
- **Defect** D12.6 — found: auditor · at: audit · cause: spec · made: Day 12 · catchable: auditor · C12.11's "with one answer made wrong it exits 1" was already true on `main` (the command exits 1 for `trend`), and its tests would have run the 300 sets; H12.4 put in shard 3 tests that take it to about 400 s, past its own 6 minutes.
- **Defect** D12.7 — found: auditor · at: audit · cause: spec · made: Day 12 · catchable: auditor · C12.7's "two ideas" let two dip ideas pass for P38's "whatever its kind"; P25 had no check; the tuned row described the reference's lock, not `_best`'s.
- **Defect** D12.8 — found: auditor · at: recheck · cause: spec · made: Day 12 · catchable: auditor · the fix's Verify line ended `# prints nothing`, which the close's replay reads as a wanted line and fails on the empty diff; H12.4 named one tuned test where C12.9 has two sharing the sets, and gave 225 s with no word that 7.0 s a set was local; `tests/shards.py` was missing from the files edited; the breaks paragraph counted Day 5's replaced C05.2 as in force.
- **Defect** D12.9 — found: review · at: Track A breaks · cause: process · made: Day 12 · catchable: track-reviewer · Track A's brief had the direction test compare numpy means as they are, so the break of C12.2 reported `np.float64(0.0010929629476290309)`: every digit of a sum numpy may order differently on another machine, a report CI's replay could miss. The test now compares floats, and the means to four decimals (`0.0011 not greater than 0.002`).
- **Defect** D12.10 — found: review · at: Track A breaks · cause: process · made: Day 12 · catchable: self · the main session ran Track A's breaks before the track-reviewer's read of the diff, not after it as `CLAUDE.md` orders; the reviewer read the diff with the breaks already recorded.
- **Defect** D12.11 — found: track-reviewer · at: Track A diff · cause: implementation · made: Day 12 · catchable: track-reviewer · no test of Track A saw the sixth field of `invent_trend`'s `Prices`, `falls`: made `{}`, all three tests passed, where `Prices` says every share is a key. `test_same_as_the_reference` now compares it with the reference's, and a fourth break shows it.
- **Defect** D12.12 — found: track-reviewer · at: Track B brief · cause: spec · made: Day 12 · catchable: auditor · C12.4's cases could not see the "at or below" half of the rule: on 60 flat days the line and the signal are both exactly 0.0, and on the 180 days and C12.5's sets the line never equals the signal the day before a crossing, so `<=` made `<` passed every test. `test_flat_prices` adds 60 flat days then a rise (buy on day 61) and then a fall (sell on day 61), beyond C12.4's words.
- **Defect** D12.13 — found: track-reviewer · at: Track B brief · cause: process · made: Day 12 · catchable: self · Track B's brief said "six tests" and that the spec named six plus `test_the_first_days`; it named seven, and C12.3's Test line holds `test_the_first_days`.
- **Defect** D12.14 — found: track-reviewer · at: Track B brief · cause: process · made: Day 12 · catchable: track-reviewer · the brief's `test_the_first_days` took the first day with a value by `[0]`, so a line with no value at all would stop on an `IndexError`, not an assertion; it now asserts first that the line has a value.
- **Defect** D12.15 — found: review · at: Track B breaks · cause: process · made: Day 12 · catchable: track-reviewer · `test_a_crossing_not_a_state` compared the list of decision days, so the break of a state rule reported a list unittest shortened (`[212 chars]`) and `break.py` refused it; a list of more than five days is now told by its count and ends (`'60 days, 61 to 120' != [61]`).
- **Defect** D12.16 — found: track-reviewer · at: Track C brief · cause: process · made: Day 12 · catchable: self · the brief's pairs card in `test_the_third_idea` had no name, so it fell back to `CARD`'s `dip-one`; it is now `pairs-one`, and `BBRSI` is imported.
- **Defect** D12.17 — found: track-reviewer · at: Track C brief · cause: spec · made: Day 12 · catchable: auditor · C12.8's "The trial of 31 Dec 2026 gave … 462 trades … 303 trades" are the numbers of the reference in `checks/pass_mark_trend.py`; the app's own code gives 463 and 304 (pass 0, fail 80, not enough 20; pass 100). The bounds the test checks are unaffected.
- **Defect** D12.18 — found: track-reviewer · at: Track C brief · cause: spec · made: Day 12 · catchable: auditor · the spec said C11.15's break needs no retire; "A track's breaks replay" counts it in force until C12.12 is ticked (the D11.42 case), and its find is gone after Track C, so it is pinned here.
- **Defect** D12.19 — found: review · at: Track C diff · cause: process · made: Day 12 · catchable: self · the implementer could not run ruff (not installed in its shell) and put the new import out of order (`I001`); installed and fixed before the commit was pushed.
- **Defect** D12.20 — found: track-reviewer · at: Track C diff · cause: spec · made: Day 12 · catchable: auditor · the spec named three earlier breaks for Track C and missed Day 6's "CI's third shard left out" and "shard 1 runs shard 3's tests too": with C12.8's test in shard 3 their report became a list unittest shortened (`[43 chars]`), which `break.py` refuses to record. A first fix edited `tests/test_shards.py`, outside the spec's In scope (the reviewer's blocker on #183); the test is back as `main` has it, and both breaks are pinned at 39982e3, where their recorded report still holds.
- **Defect** D12.21 — found: CI · at: Track C PR · cause: process · made: Day 12 · catchable: self · the style check ran locally with a ruff other than CI's pinned 0.17.3 (`STYLE_CHECK_COMMAND`, which `pre-push.py` could not read), so FURB192 on `sorted(wrong)[0]` in `tests/test_shards.py` was met only in CI; that edit has since been withdrawn with the rest of the test's change (D12.20).
- **Defect** D12.22 — found: track-reviewer · at: Track D brief · cause: process · made: Day 12 · catchable: self · the brief's seen-red command left out C12.9's four tests, on the ground that they fail at the import on `main`, which is why they belong in it: as written, four `new` tests would not have been seen red.
- **Defect** D12.23 — found: track-reviewer · at: Track D brief · cause: process · made: Day 12 · catchable: self · the brief's stand-in gave the worthless idea 80 sets that opened the newer prices, the try-pass-mark trial's number, which has no lock; a real run of the planted worthless idea opens 2 of 100 (98 not locked), and the stand-in now gives that.
- **Defect** D12.24 — found: track-reviewer · at: Track D brief · cause: process · made: Day 12 · catchable: self · the brief's one-line `TUNED` lists ran past ruff's line length and it asked for `ruff format --check` only; it now asks for `ruff format` on the new files first.
- **Defect** D12.25 — found: review · at: Track D diff · cause: process · made: Day 12 · catchable: self · the brief gave the stand-in's cheat and changed-idea reasons in words the code does not write (`are taken away`, `no longer matches its fingerprint`; the code writes `later prices are doubled` and `is not the file that was locked`), and a `PLAN` no test used; the judge reads only the reasons' first words, so no test could see it. Fixed before the PR.
- **Defect** D12.26 — found: track-reviewer · at: Track D diff · cause: spec · made: Day 12 · catchable: auditor · no test sees that the planted trend ideas run as the kind `trend`: the kind reaches only the card's rule in words and its fingerprint, and a dip card gives the same results, so `kind="trend"` in `app/planted_trend.py` could be `"dip"` with every test green; left as a known limit, said in the PR.
- **Defect** D12.27 — found: track-reviewer · at: Track D diff · cause: process · made: Day 12 · catchable: self · Track D's PR draft counted 275 changed test lines; `git diff --numstat` gives 264.
- **Defect** D12.28 — found: close · at: close · cause: spec · made: Day 12 · catchable: close · on `main`'s run of the Tests at `e1aac1d` (53155919923), shard 1 took 7 min 57 s against the job's 8-minute timeout, where H12.4 estimated about 330 s and #184's own run gave 4 min 24 s; shards 2 to 4 took 5 min 14 s, 2 min 15 s and 3 min 2 s. The two tuned trend tests left in no shard run there beside Day 6's and Day 11's slow tests, and a slower runner cancels the job. Nothing before the merge could see it: the pull request's run was 3 min 33 s faster. Not fixed here; H12.5.
- **Hand-off** H12.5 → the maintainer: shard 1 at 7 min 57 s of its 8 (D12.28). A fifth shard for the two tuned trend tests, as H12.4 left to the maintainer, or a cheaper test of the tuned idea; until then a slow runner fails the Tests on any pull request.
- **Closed** on 1 Jan 2027 on `e1aac1d`: 12 of 12 criteria ticked, 11 `new` and 1 `hold`
  (`break-lines.py --spec` read 0 of 0 before, 21 of 21 now; the tracks recorded every break
  with `break.py --record`). The tracks wrote D12.9 to D12.27 into these Notes themselves;
  D12.28 is the close's. The Verify block ran 21 tests and 26 tests, `OK` both, its `git diff
  --stat` printed nothing and its three commands exited 0, in 29 min 24 s on 8 cores.
  `git diff --stat 44752c0 main -- tests/` touched, of the older tests, only `tests/shards.py`,
  `tests/test_ideas.py` and `tests/test_planted_pairs.py`, as In scope says.
- **Departures:** Day 6's breaks "CI's third shard left out" and "shard 1 runs shard 3's tests
  too", which the spec did not name, and C11.15's, which it said needs no retire, were pinned at
  39982e3 by Track C (D12.18, D12.20); C12.8's trade counts are 463 and 304 with the app's code,
  not the reference's 462 and 303 (D12.17); `test_flat_prices` tests more than C12.4's words (D12.12).
- **H12.4, answered:** on #184 the shards took 4 min 24 s, 3 min 30 s, 4 min 22 s and 1 min 37 s;
  on `main` after it, 7 min 57 s, 5 min 14 s, 2 min 15 s and 3 min 2 s (D12.28, H12.5).
  **Settled after the close:** H10.2, both checks for the future stay (the maintainer, 1 Jan 2027).
  **Still open:** H12.2 and H12.3 (the maintainer's), H11.2 (Day 13).
- **Not a phase's last close:** Phase 5 runs to Day 13, so no blind relabel here.
