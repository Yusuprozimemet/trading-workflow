# Day 06 — The planted ideas, and BBRSI's card

**Phase:** 1 · **Depends on:** Day 5 · **Expected PRs:** 6

## Goal
The workflow gets the right answer for each planted dip idea, the worthless, the tuned, the good,
the cheating and the one changed after its lock, and the card of the first real idea is ready for
the maintainer to run.

## In scope
- `app/planted.py`, with these functions, each returning plain dicts and lists:
  - Track A: `one_set(idea, seed)` runs `worthless`, `tuned` or `good` on one price set in a
    temporary home of its own and returns a result `{"end", "reason", "opened", "tries",
    "locked"}`: `end` is the verdict (`pass`, `fail`, `not enough evidence`), `refused`, or
    `not locked` when no try was good enough to lock; `reason` is the refusal's reason or `None`;
    `opened` is whether the record has an `opened` line; `tries` the settings of each `try` line
    of the home's record, in order, read before the home is removed; `locked` the locked settings
    or `None`. `the_sets(idea, seeds, workers=None)` returns the results of the seeds in the
    seeds' order, run in `workers` processes (`os.cpu_count()` when `None`) started by
    `multiprocessing.get_context("spawn")`, as Windows starts them, on every system.
  - Track B: `cheat(file_name)` runs the idea of `planted/<file_name>` and
    `changed_after_its_lock(edit=True)` the changed idea (`edit=False`: the same, left unchanged);
    each returns a result of the same form.
  - Track C: `run_dip(workers=None)` returns `(worthless, tuned, good, cheats, changed)`: the three
    lists of results, a dict of the three cheats' results by file name, and the changed idea's
    result. `judge(worthless, tuned, good, cheats, changed)` returns `(lines, all_right)`. The
    command `planted` prints `judge(*run_dip())`'s lines and exits 0 when `all_right`, 1 when not.
- `planted/whole_history_high.py` and `planted/centred_average.py`: two more strategies that cheat.
- `ideas/bbrsi.json`: the card of the first real idea.

## Out of scope
- Running BBRSI on real prices: the maintainer's (`plan.md`, rule 5). See H06.1.
- The planted ideas for pairs and trend — Phase 5.
- A weaker good idea: how often a weak but real dip idea is missed is not counted here.

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | worthless, tuned and good, on 100 price sets each: C06.1–C06.4 |
| B | | the cheats and the changed idea: C06.5–C06.6 |
| C | | the judge and the command: C06.7–C06.9 |
| D | | BBRSI's card: C06.10; depends on no other track |

## The planted ideas, exactly

Each planted idea gets a home of its own for each price set, a temporary folder, so it is the
first to open that home's newer prices and its limit for luck is 0.05. Each idea goes the whole way of Day 5:
`propose`, `approve`, `try_older`, `lock`, `final`. Every planted card's shares are `S01` to `S20`
in that order, the shares of invented prices (H04.2). "Not a pass" is every end but the verdict
`pass`: `not locked`, `refused`, `fail`, or `not enough evidence`.

| Planted idea | Prices | What is done |
|---|---|---|
| worthless | `random`, seeds 1000 to 1099 | BBRSI with `plan.md`'s settings: one try; locked and tested if good enough |
| tuned | the same | 27 tries, in this order: `band_days` 10, 20, 30; for each, `band_width` 1.5, 2.0, 2.5; for each, `rsi_buy` 25, 30, 35. The try with the highest profit above holding, the first of equal ones, is locked if it was good enough, and tested |
| good | `dip`, seeds 5000 to 5099 | as the worthless one |
| cheating | `random`, seed 1000 | three ideas, one for each file of `planted/`: `tomorrow.py`, `whole_history_high.py` (buys when the close is under 80% of the highest close of all days), `centred_average.py` (buys when the close is under the average of the 5 days around it, two of them later) |
| changed after its lock | `dip`, seed 5000 | a copy of BBRSI, locked; then `rsi_buy`'s 30 in the file is made 31; then `final` |

`python -m app planted dip` prints one line for each and exits 0 when all are right. A refused
line prints the reason up to its first `: `, so no path or temporary name is printed. On today's
code (the spec-auditor's run, 30 Dec 2026) the lines are:

```
worthless: not a pass in 99 of 100 (24 reached the newer prices)
tuned: not a pass in 100 of 100 (53 reached the newer prices, 27 tries each)
good: pass in 100 of 100
cheating, tomorrow.py: refused: used the future
cheating, whole_history_high.py: refused: used the future
cheating, centred_average.py: refused: used the future
changed after its lock: refused: changed after it was locked
```

A line the judge finds wrong is the same line with `WRONG: ` before it.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [x] C06.1 **new** — The worthless idea is not a pass in at least 95 of its 100 price sets, and
      `the_sets("worthless", range(1000, 1004), workers=1)` equals the same with `workers=4`. Red
      today: `No module named 'app.planted'`.
      Test: `PlantedTest.test_worthless_does_not_pass`
      Plan: P02 "Not a pass, in at least 95 of 100 invented price sets"
      Evidence: `PlantedTest.test_worthless_does_not_pass` (#58), seen red first on `4569fae`'s code. The breaks of `ShardsTest`'s two tests and of `dashboard.tests.test_views_pr_times`, which no criterion names (the Departure of the three shards, Notes), are here too: they keep this criterion's slow test run in CI, once.
      broken: a set never locked counted as a pass, for the worthless idea → AssertionError: 23 not greater than or equal to 95 : worthless sets not a pass
      broken: the result's opened field read from the worker process → AssertionError: Lists differ: [1000, 1001, 1002, 1003] != []
      broken: CI's third shard left out → AssertionError: False is not true : 3 tests not run exactly once, the first test_good_passes
      broken: a slow test's name misspelt → AssertionError: Lists differ: ['test_planted.PlantedTest.test_good_pass'] != []
      broken: shard 1 runs shard 3's tests too → AssertionError: False is not true : 3 tests not run exactly once, the first test_good_passes
      broken: a shard's limit moved without the dashboard's → AssertionError: '9' != '8'
- [x] C06.2 **new** — The tuned idea is not a pass in at least 95 of its 100 price sets, and each
      of the 100 results' `tries` holds the 27 settings in the order given. Red today:
      `No module named 'app.planted'`.
      Test: `PlantedTest.test_tuned_does_not_pass` and `PlantedTest.test_tuned_counts_27_tries`
      Plan: P03 "Not a pass on the newer prices, in at least 95 of 100 invented price sets"; P39 "becomes the planted tuned idea"
      Evidence: `PlantedTest.test_tuned_does_not_pass` and `PlantedTest.test_tuned_counts_27_tries` (#58), seen red first on `4569fae`'s code.
      broken: a set never locked counted as a pass, for the tuned idea → AssertionError: 53 not greater than or equal to 95 : tuned sets not a pass
      broken: the tuned tries' band widths out of the spec's order → AssertionError: Tuples differ: (10, 2.0, 14, 25, 70) != (10, 1.5, 14, 25, 70)
- [x] C06.3 **new** — In at least 30 of the 100 sets the tuned idea's result has `opened` true;
      in at least one of those its `locked` settings are not `plan.md`'s. So the tuning does find
      a profit on the older prices, and the newer prices are what stops it. Red today:
      `No module named 'app.planted'`.
      Test: `PlantedTest.test_tuning_reaches_the_newer_prices`
      Plan: P42 "the planted tuned idea must not pass"
      Evidence: `PlantedTest.test_tuning_reaches_the_newer_prices` (#58), seen red first on `4569fae`'s code.
      broken: the best try never locked → AssertionError: 0 not greater than or equal to 30 : tuned sets that opened the newer prices
- [x] C06.4 **new** — The good idea gets the verdict `pass` in at least 95 of its 100 price sets.
      Red today: `No module named 'app.planted'`.
      Test: `PlantedTest.test_good_passes`
      Plan: P04 "Pass, in at least 95 of 100 invented price sets"
      Evidence: `PlantedTest.test_good_passes` (#58), seen red first on `4569fae`'s code.
      broken: the good idea's verdict read as fail → AssertionError: 0 not greater than or equal to 95 : good sets passed
- [x] C06.5 **new** — `cheat(name)` for each of the three files ends `refused`, with a reason that
      starts with `used the future: `; `opened` is false and `tries` is empty. Red today:
      `module 'app.planted' has no attribute 'cheat'`.
      Test: `PlantedCheatTest.test_the_three_cheats_are_refused`
      Plan: P05 "Refused, with the reason"; P40 "scaling by the highest price of the whole history"
      Evidence: `PlantedCheatTest.test_the_three_cheats_are_refused` (#64), seen red first on `1e2657d`'s code.
      broken: the whole history's high made the highest close so far → AssertionError: 'not locked' != 'refused'
      broken: the centred average made the average of the last five days → AssertionError: 'not locked' != 'refused'
- [x] C06.6 **new** — `changed_after_its_lock()` ends `refused`, with a reason that starts with
      `changed after it was locked: `, and `opened` false; `changed_after_its_lock(edit=False)`
      ends `pass`. Red today: `module 'app.planted' has no attribute 'changed_after_its_lock'`.
      Test: `PlantedCheatTest.test_changed_after_its_lock_is_refused`
      Plan: P06 "Refused, with the reason"
      Evidence: `PlantedCheatTest.test_changed_after_its_lock_is_refused` (#64), seen red first on `1e2657d`'s code.
      broken: the changed idea's edit skipped before its final test → AssertionError: 'pass' != 'refused'
      broken: the copy edited when edit is False → AssertionError: 'refused' != 'pass'
- [x] C06.7 **new** — With `app.planted.run_dip` replaced by stand-in results with the counts
      above (`mock.patch`, without `create=True`), `main(["planted", "dip"])` prints exactly the
      seven lines above and returns 0. Red today: `does not have the attribute 'run_dip'`.
      Test: `PlantedCommandTest.test_seven_lines`
      Plan: P19 "The five planted ideas get the right answers"; P07 "gets its own five"
      Evidence: `PlantedCommandTest.test_seven_lines` (#65), seen red first on `40a1283`'s code.
      broken: the command's exit 1 for a wrong answer made 1 for a right one → AssertionError: 1 != 0
      broken: a refusal's whole reason printed → AssertionError: False is not true : line 4: cheating, tomorrow.py: refused: used the future: the decisio
- [x] C06.8 **new** — `judge` says not `all_right`, and its line for the one that is wrong starts
      with `WRONG: `, for each of: 94 worthless sets not a pass; 94 tuned sets not a pass; a tuned
      result with 26 tries; 94 good sets a pass; a cheat that ends other than `refused`; a changed
      idea that got a verdict. It says `all_right` for 95 worthless, 95 tuned and 95 good. With one
      of the wrong ones as stand-in, `main(["planted", "dip"])` returns 1. The test reads
      `app.planted.judge` as an attribute of the imported module. Red today:
      `module 'app.planted' has no attribute 'judge'`.
      Test: `PlantedCommandTest.test_a_wrong_answer_fails_the_command`
      Plan: P19 "The five planted ideas get the right answers"
      Evidence: `PlantedCommandTest.test_a_wrong_answer_fails_the_command` (#65), seen red first on `40a1283`'s code.
      broken: the mark made 94 of 100 → AssertionError: True is not false : judged all right
      broken: the tuned tries not counted → AssertionError: True is not false : judged all right
      broken: a wrong line not marked WRONG → AssertionError: 'changed after its lock: pass' != 'WRONG: changed after its lock: pass'
      broken: a cheat judged right whatever its end → AssertionError: True is not false : judged all right
      broken: the changed idea judged right whatever its end → AssertionError: 0 != 1
      broken: the good idea judged right only above 95 → AssertionError: False is not true : 95 of 100 judged wrong
- [x] C06.9 **new** — `python -m app planted pairs` and `planted trend` print
      `kind "pairs" is not built yet`, or `"trend"`, and exit 1. Red today: `invalid choice:
      'planted'`, exit 2.
      Test: `PlantedCommandTest.test_other_kinds_are_not_built`
      Plan: P07 "Each kind of idea (dip, pairs, trend) gets its own five"
      Evidence: `PlantedCommandTest.test_other_kinds_are_not_built` (#65), seen red first on `40a1283`'s code.
      broken: an idea not built yet exits 0 → AssertionError: 0 != 1 :
- [x] C06.10 **new** — `ideas/bbrsi.json` is a card `propose` accepts: its kind is `dip`, its
      strategy `strategies/bbrsi.py`, its settings 20 days, 2.0 deviations, 14 days, 30 and 70, and
      its shares equal `app.shares.TWENTY`, in that order (`propose` does not check shares). Its
      `rule` and `reason` are non-empty. Red today: there is no `ideas/bbrsi.json`.
      Test: `BbrsiCardTest.test_the_card`
      Plan: P28 "twenty US shares"; P26 "the RSI (14 days) is under 30"
      Evidence: `BbrsiCardTest.test_the_card` (#66), seen red first on `20298bf`'s code.
      broken: the band's width written as a whole number → AssertionError: Tuples differ: ('band_width', 'int', 2) != ('band_width', 'float', 2.0)
      broken: two shares swapped → AssertionError: Tuples differ: (0, 'PEP') != (0, 'KO')
      broken: the card's kind made pairs → AssertionError: 'pairs' != 'dip'
      broken: the card's reason left empty → AssertionError: '' is not true

## Verify
```bash
python -m unittest discover -s tests
python -m app planted dip
```

## Notes
- **Tried before this spec, 29 Dec 2026** (`python checks/pass_mark_dip.py`): on these seeds the
  worthless idea passed once in 100 and 24 sets reached the newer prices; the tuned one never
  passed and 54 reached them; the good one passed 100 times. On 1,000 sets: 14, 9 and 977. The
  spec-auditor's run of the workflow on today's code, through `app.ideas`, gave the same but 53
  tuned sets reaching the newer prices; the lines above are from that run.
- The app rounds to the cent and the trial did not, and the trial ran no check for a future price,
  so a count may differ by one or two. A larger difference means the code and the trial disagree:
  find which is wrong. Do not move a seed or a mark to make a count fit.
- **Stop and ask:** if a mark is missed with code that matches the trial, the workflow or the pass
  mark is wrong. That is a change of `plan.md`, not a patch.
- **Known limit:** the good idea's effect is strong (Day 4's Notes). The planted ideas test the
  workflow, not the market (`plan.md`, "What can go wrong").
- **Time (picks up H02.2 and H03.3).** This is the slowest Day. Measured by the spec-auditor on
  today's code, one core: a tuned set 7.7 s, a worthless set 1.2 s, a good set 2.4 s; one check for
  a future price about 1 s, one run on the older prices 0.12 s. About 478 checks of 15 runs each
  (7 days checked on the older prices, two runs each, and one) and 2,700 tuned tries. From the
  per-set times, about 19 minutes in one process; measured, 510 s with 8 processes on 8 cores.
  Neither is a criterion. So the sets run side by side (`workers`), the counts
  must not depend on the order (C06.1), `PlantedTest` works out the 300 runs once for the class,
  and the command's tests use stand-in results (C06.7, C06.8), so only Verify and the close run
  the whole command. Say in Track A's PR how long `PlantedTest` takes in CI: the kit runs every
  break twice. Over ten minutes there for one run, stop and ask.
- **Assumed** — CI's runner has more than one core: `python -c "import os; print(os.cpu_count())"`
  in Track A's CI log. The processes start by spawn everywhere, so Linux's CI runs the way Windows
  does, and C06.1's equality is checked under it; the work is a function at the top of
  `app/planted.py`, as spawn needs.
- H04.5 is not picked up: the command prints counts, not `try-pass-mark`'s average or its `good`
  line, so nothing here reads that rounding or that exit code. It stays open for the next change of
  `try-pass-mark`.
- **For Track C's brief:** `specs/breaks/day-0[1-5].json` record 31 finds in `app/__main__.py`,
  each of which must occur once (among them `print(problem)`, `return 1` then `try:`,
  `if args.out is not None:`, `if closed:`, `choices=("dip",)`). No find recorded for
  `app/__main__.py` may occur twice after Track C: list them in the brief, and add the command
  through a helper, as `_add_download` is.
- Track C is likely the largest; if its diff passes 400 changed lines, it carries an `Oversized:`
  line or splits.
- `whole_history_high.py` and `centred_average.py` are mistakes from freqtrade's folder of
  strategies that cheat on purpose, written again; no code is copied.
- **Hand-off** H06.1 → the maintainer: with the download's report at `no gaps` (H03.1), run the
  first real idea on real prices, in a home outside the repository:
  `python -m app idea propose ideas/bbrsi.json --home <home>`, then `approve`, `try`, `lock` and
  `final` with `--prices <the folder of real prices>`. Between its lock and its final test `strategies/bbrsi.py` must not change by one
  letter, or the idea is refused for good. Phase 1 is done when BBRSI has a verdict;
  whatever the verdict is, it does not show whether the workflow works.
- **Hand-off** H06.2 → Phase 5: the five planted ideas for pairs and for trend. P07 is owned by
  Day 6 but two thirds of it are Phase 5's: C06.9 only keeps pairs and trend from being faked.
- **Defect** D06.1 — found: auditor · at: audit · cause: spec · made: Day 06 · catchable: auditor ·
  the time of the 300 runs was given as about 7 minutes on one core; it is about 19, and the
  command's test ran the whole command twice more.
- **Defect** D06.2 — found: auditor · at: audit · cause: spec · made: Day 06 · catchable: auditor ·
  the changed idea's printed line held a temporary path, so "a second run prints the same lines"
  could not hold.
- **Defect** D06.3 — found: auditor · at: audit · cause: spec · made: Day 06 · catchable: auditor ·
  In scope named no function of `app/planted.py`, so C06.6's and C06.8's Red today ("no
  `app/planted.py`") was stale at Track B's start, and C06.6 was already true through Day 5's code.
- **Defect** D06.4 — found: auditor · at: audit · cause: spec · made: Day 06 · catchable: auditor ·
  no source was given for the records of the temporary homes, or for how the command is shown a
  wrong count.
- **Defect** D06.5 — found: auditor · at: audit · cause: spec · made: Day 06 · catchable: auditor ·
  the planted cards' shares were unsaid (H04.2), the 95 boundary of the judge untested, "plain
  words" uncheckable, ties among the tuned tries unsaid, and 54 and 14 runs were the trial's, not
  the app's (53, 15).
- **Defect** D06.6 — found: auditor · at: recheck · cause: spec · made: Day 06 · catchable: auditor ·
  the first fix gave C06.7 the Red today `invalid choice: 'planted'`, which `mock.patch` of a
  missing `run_dip` never reaches; listed 6 of the 31 recorded finds of `app/__main__.py`; left
  spawn untried; and gave the time as 17 minutes where its own figures give 19.
- **The answer to the question in #55** (an agent's, for this test run): Build Track A now; leave .github/, time limits, seeds and marks unchanged. In PlantedTest, work out each idea's 100 sets only when a test first needs them, once per process, never cached on disk; record this departure from "the 300 runs once" in the Notes. Open the pull request and let CI measure. If "Project tests, shard 1" or "Track tests seen red" times out, do not loosen anything: park with the job's name and measured times.
- **The answer to the question in #59** (an agent's, for this test run): Split in #58; this replaces #55's ban on .github/ for tests.yml only. Use matrix [1, 2, 3]: shard 2 runs PlantedTest's three tuned tests in one process, shard 3 its worthless and good tests, shard 1 everything else, including future tests. Add a test, broken once, that every discovered test runs in exactly one shard. Keep the 5-minute limit, job names, seeds and marks. Record the departure in Notes. If any job still times out, park with each job's times.
- **Departure** (Track A, as the answer to #55 asks): `PlantedTest` works out each idea's 100 sets
  when a test first needs them, once per process, never cached on disk, not once for the class.
  CI's "Track tests seen red" runs each test in its own process, so there the tuned sets run three
  times.
- **Departure** (Track A, as the answer to #59 asks): CI runs the project's tests in three shards,
  `python -m tests.shards <1 to 3>`: 2 runs the three tests of
  the tuned idea, 3 the worthless and the good, 1 every other test, a new one included.
  `ShardsTest` checks that the shards together run each test once. `python -m unittest discover -s
  tests` still runs them all in one process.
- **Departure** (Track A, the maintainer's decision, 30 Dec 2026; it replaces "Keep the 5-minute
  limit" in the answer to #59): each shard is stopped at 8 minutes, not 5. Shard 2 passed in 4 min
  46 s, and more shards cannot help: its three tests share the tuned idea's 100 sets. No test, seed
  or mark changed.
- **Defect** D06.7 — found: track-reviewer · at: Track A brief · cause: process · made: Day 06 ·
  catchable: track-reviewer · the brief compared whole settings dicts and whole result lists with
  `assertEqual`, whose failure line unittest shortens to "[N chars]", which `break.py` refuses; short
  tuples and a list of differing seeds are compared now.
- **Defect** D06.8 — found: track-reviewer · at: Track A brief · cause: process · made: Day 06 ·
  catchable: track-reviewer · the brief left out the Note "Assumed" (CI's log shows the runner's
  cores) and did not say who records the departure from "the 300 runs once"; the test prints the
  cores once, and the departure is above.
- **Defect** D06.9 — found: Track A · at: Track A build · cause: implementation · made: Day 06 ·
  catchable: track-reviewer · the brief locked the most profitable of the good-enough tries, where
  the spec's table (and `checks/pass_mark_dip.py`) locks the most profitable try only if it is good
  enough: 68 tuned sets opened the newer prices, not 53. The implementer stopped on the count, and
  the main session changed `_best`.
- **Defect** D06.10 — found: track-reviewer · at: Track A diff · cause: implementation · made: Day 06 ·
  catchable: track-reviewer · the tests' `_has` asserted a key in the whole result, whose failure
  line prints the result's `reason`, which can hold the strategy's absolute path from Track B on;
  it asserts against the sorted keys now.
- **Defect** D06.11 — found: track-reviewer · at: Track A diff · cause: process · made: Day 06 ·
  catchable: track-reviewer · the PR draft called CI's time limits a risk where its own times make
  "Project tests, shard 1" all but certain to time out, gave no CI time, called the cores line
  printed once (it is once per process), and claimed the re-raise of a non-refusal without saying
  no Track A test reaches it; the PR says each now.
- **Defect** D06.12 — found: CI · at: Track A pull request · cause: spec · made: Day 06 ·
  catchable: auditor · the spec put about 19 minutes of one core's work in `PlantedTest` and did not
  set it against the 5-minute limit of "Project tests, shard 1", which stopped it on #58.
- **Defect** D06.13 — found: track-reviewer · at: Track B diff · cause: process · made: Day 06 ·
  catchable: track-reviewer · the planned breaks reached only the edited half of C06.6, so
  `changed_after_its_lock(edit=False)` ending `pass` was never seen failing; a fourth break (the
  copy edited when edit is False) covers it.
- **Defect** D06.14 — found: track-reviewer · at: Track B diff · cause: process · made: Day 06 ·
  catchable: track-reviewer · the PR draft counted 119 changed lines (insertions only; the diff was
  123) and called five runs four.
- **Defect** D06.15 — found: track-reviewer · at: Track B brief · cause: process · made: Day 06 ·
  catchable: track-reviewer · the brief left the test file's docstring at C06.1 to C06.4 and did not
  list Track A's break finds in `app/planted.py` that new code must not repeat; both are in the
  brief now.
- **Defect** D06.16 — found: review · at: Track B diff · cause: implementation · made: Day 06 ·
  catchable: track-reviewer · the two new strategies' docstrings said "below the highest close" and
  "the average of the two days either side", not the spec's 80% and five days; corrected before the
  commit.
- **Defect** D06.17 — found: track-reviewer · at: Track C brief · cause: process · made: Day 06 ·
  catchable: track-reviewer · the brief compared each printed line with `assertEqual`, which
  shortens a line over 80 characters (a `WRONG: tuned` line is 83) to "[N chars]", and gave the
  changed idea's stand-in reason a `/tmp` path that a break of `_shown` would print; the lines are
  compared with `assertTrue` now and the path is gone.
- **Defect** D06.18 — found: track-reviewer · at: Track C brief · cause: process · made: Day 06 ·
  catchable: track-reviewer · the brief put C06.8's six cases and the boundary inside one test,
  likely over CLAUDE.md's 60 lines a function; module-level helpers build them now.
- **Defect** D06.19 — found: track-reviewer · at: Track C diff · cause: process · made: Day 06 ·
  catchable: track-reviewer · two planned breaks of the judge's cheat and changed checks would have
  been caught by an `AttributeError` on a stand-in's empty reason, not by an assertion, and no break
  reached the 95 boundary; the breaks make the checks true instead, and a ninth reaches the boundary.
- **Defect** D06.20 — found: track-reviewer · at: Track D brief · cause: process · made: Day 06 ·
  catchable: track-reviewer · the brief compared the card's settings and shares as whole lists, over
  80 characters, which unittest shortens to "[N chars]" and `break.py` refuses, so the breaks of a
  setting or a share could not be recorded; each setting and each share is compared on its own now.
- **Close:** 10 of 10 criteria ticked, each seen red by `seen-red.py` on the code before its
  track and broken on purpose at least once: 27 breaks, every one recorded by `break.py --record`
  in its track's PR (`specs/breaks/day-06.json`); `break-lines.py --spec` finds 27 of 27 `broken:`
  lines agreeing. The four breaks of `ShardsTest` and of the dashboard's test of the shards' limit,
  which no criterion names, are cited under C06.1, as Day 4 cited its unnamed tests' breaks.
- **Verify** (close, 8 cores, while other tests ran beside it): `python -m app planted dip` printed
  the seven lines of "The planted ideas, exactly": worthless not a pass in 99 of 100 (24 reached
  the newer prices), tuned in 100 of 100 (53, 27 tries each), good a pass in 100 of 100, the three
  cheats and the changed idea refused; exit 0, in 9 min 10 s.
- **Relabelled blind** (Phase 1's last close; Days 4, 5 and 6, 96 Defect lines, none relabelled
  before): the defect-rater agrees on the stage of 94, the cause of 70 and the day of 95. Of the 26
  cause disagreements, 24 are tagged `process` and read `implementation` by the rater. 20 of them
  are faults in a track's brief, found by the track-reviewer before any code: kept, since no code
  existed to "not do" what the spec said, but `specs/README.md` does not say so (H06.3). The other
  four were found with code written, each decided on its own: D04.13 and D04.19 (a diff's tests
  reached too little) changed to `implementation` in Day 4's Notes, as D05.28 and D05.33, test gaps
  found in a diff, were tagged; D06.9 (the implementer built the brief's lock rule, which the spec's
  table contradicts, and stopped on the count) changed to `implementation`, the code did not do what
  the spec said; D04.18 (a diff's test compared eight amounts as one list, whose failure text
  `break.py` refuses) kept `process`: the code met the spec, and the fault was in fitting the record
  of the breaks. D05.37 (rater: `environment`, `made: none`): kept, the session ran
  `break.py --record` with the interpreter's full path and did not read the manifest it wrote.
  D05.41 (rater: `process`): kept `spec`, the stale Red today was the spec's text. D04.22 (rater:
  stage unclear) and D06.3 (rater: before merge): kept, their `at:` fields say a Track C brief and
  the audit.
- **Hand-off** H06.3 → the maintainer, for `specs/README.md`: say which `cause:` a fault in a
  track's brief takes when the track-reviewer finds it before any code (a wrong test or a wrong
  piece of planned code); Phase 1 tags it `process` and a blind reader `implementation` (20 times).
- **Defect** D06.21 — found: driver reviewer · at: close PR · cause: process · made: Day 06 ·
  catchable: self · the close's first relabel decision kept 24 `process` tags as faults "found
  before any code", where D04.13, D04.18 and D04.19 were found in a diff and D06.9 at Track A's
  build; those four are decided on their own above, and H06.3 counts 20.
