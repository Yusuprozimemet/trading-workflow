# Day 06 — The planted ideas, and BBRSI's card

**Phase:** 1 · **Depends on:** Day 5 · **Expected PRs:** 5

## Goal
The workflow gets the right answer for each planted dip idea, the worthless, the tuned, the good,
the cheating and the one changed after its lock, and the card of the first real idea is ready for
the maintainer to run.

## In scope
- `app/planted.py`, and the command `planted`. `planted/whole_history_high.py` and
  `planted/centred_average.py`: two more strategies that cheat.
- `ideas/bbrsi.json`: the card of the first real idea.

## Out of scope
- Running BBRSI on real prices: the maintainer's (`plan.md`, rule 5). See H06.1.
- The planted ideas for pairs and trend — Phase 5.
- A weaker good idea: how often a weak but real dip idea is missed is not counted here.

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | worthless, tuned and good, on 100 price sets each: C06.1–C06.4 |
| B | | the cheats, the changed idea and the command: C06.5–C06.9 |
| C | | BBRSI's card: C06.10 |

## The planted ideas, exactly

Each planted idea gets a home of its own for each price set, a temporary folder, so it is the
first to open that home's newer prices and its limit for luck is 0.05. Each idea goes the whole way of Day 5:
`propose`, `approve`, `try_older`, `lock`, `final`. "Not a pass" is every end but the verdict
`pass`: failed on the older prices, refused, `fail`, or `not enough evidence`.

| Planted idea | Prices | What is done |
|---|---|---|
| worthless | `random`, seeds 1000 to 1099 | BBRSI with `plan.md`'s settings: one try; locked and tested if good enough |
| tuned | the same | 27 tries, in this order: `band_days` 10, 20, 30; for each, `band_width` 1.5, 2.0, 2.5; for each, `rsi_buy` 25, 30, 35. The try with the highest profit above holding is locked if it was good enough, and tested |
| good | `dip`, seeds 5000 to 5099 | as the worthless one |
| cheating | `random`, seed 1000 | three ideas, one for each file of `planted/`: `tomorrow.py`, `whole_history_high.py` (buys when the close is under 80% of the highest close of all days), `centred_average.py` (buys when the close is under the average of the 5 days around it, two of them later) |
| changed after its lock | `dip`, seed 5000 | a copy of BBRSI, locked; then `rsi_buy`'s 30 in the file is made 31; then `final` |

`python -m app planted dip` prints one line for each and exits 0 when all are right:

```
worthless: not a pass in 99 of 100 (24 reached the newer prices)
tuned: not a pass in 100 of 100 (54 reached the newer prices, 27 tries each)
good: pass in 100 of 100
cheating, tomorrow.py: refused: used the future: ...
cheating, whole_history_high.py: refused: used the future: ...
cheating, centred_average.py: refused: used the future: ...
changed after its lock: refused: changed after it was locked: ...
```

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [ ] C06.1 **new** — The worthless idea is not a pass in at least 95 of its 100 price sets. Red
      today: there is no `app/planted.py`.
      Test: `PlantedTest.test_worthless_does_not_pass`
      Plan: P02 "Not a pass, in at least 95 of 100 invented price sets"
- [ ] C06.2 **new** — The tuned idea is not a pass in at least 95 of its 100 price sets, and the
      record of every one of the 100 homes holds 27 `try` lines for it, with the 27 settings in the
      order given. Red today: there is no `app/planted.py`.
      Test: `PlantedTest.test_tuned_does_not_pass` and `PlantedTest.test_tuned_counts_27_tries`
      Plan: P03 "Not a pass on the newer prices, in at least 95 of 100 invented price sets"; P39 "becomes the planted tuned idea"
- [ ] C06.3 **new** — In at least 30 of the 100 sets the tuned idea found a good-enough try, was
      locked and opened the newer prices; in at least one of those the locked settings are not
      `plan.md`'s. So the tuning does find a profit on the older prices, and the newer prices are
      what stops it. Red today: there is no `app/planted.py`.
      Test: `PlantedTest.test_tuning_reaches_the_newer_prices`
      Plan: P42 "the planted tuned idea must not pass"
- [ ] C06.4 **new** — The good idea gets the verdict `pass` in at least 95 of its 100 price sets.
      Red today: there is no `app/planted.py`.
      Test: `PlantedTest.test_good_passes`
      Plan: P04 "Pass, in at least 95 of 100 invented price sets"
- [ ] C06.5 **new** — Each of the three cheating ideas ends `refused`, with a reason that starts
      with `used the future: `; its record has no `try` line and no `opened` line. Red today: there
      are no `planted/whole_history_high.py` and `planted/centred_average.py`.
      Test: `PlantedTest.test_the_three_cheats_are_refused`
      Plan: P05 "Refused, with the reason"; P40 "scaling by the highest price of the whole history"
- [ ] C06.6 **new** — The idea changed after its lock ends `refused`, with a reason that starts with
      `changed after it was locked: `, and its record has no `opened` line. The same idea left as
      it was gets the verdict `pass`. Red today: there is no `app/planted.py`.
      Test: `PlantedTest.test_changed_after_its_lock_is_refused`
      Plan: P06 "Refused, with the reason"
- [ ] C06.7 **new** — `python -m app planted dip` prints the seven lines in the form above and exits
      0. A second run prints the same lines. Red today: `app` knows no `planted`.
      Test: `PlantedCommandTest.test_seven_lines`
      Plan: P19 "The five planted ideas get the right answers"; P07 "gets its own five"
- [ ] C06.8 **new** — The function that judges the counts says wrong, and the command exits 1, for
      each of: 94 worthless sets not a pass; 94 tuned sets not a pass; 94 good sets a pass; a cheat
      that was not refused; a changed idea that got a verdict. The line of the one that is wrong
      starts with `WRONG: `. Red today: there is no `app/planted.py`.
      Test: `PlantedCommandTest.test_a_wrong_answer_fails_the_command`
      Plan: P19 "The five planted ideas get the right answers"
- [ ] C06.9 **new** — `python -m app planted pairs` and `planted trend` print
      `kind "pairs" is not built yet`, or `"trend"`, and exit 1. Red today: `app` knows no `planted`.
      Test: `PlantedCommandTest.test_other_kinds_are_not_built`
      Plan: P07 "Each kind of idea (dip, pairs, trend) gets its own five"
- [ ] C06.10 **new** — `ideas/bbrsi.json` is a card `propose` accepts: its kind is `dip`, its
      strategy `strategies/bbrsi.py`, its settings 20 days, 2.0 deviations, 14 days, 30 and 70, and
      its shares the twenty of `app/shares.py` in that order. Its `rule` and `reason` are in plain
      words. Red today: there is no `ideas/bbrsi.json`.
      Test: `BbrsiCardTest.test_the_card`
      Plan: P28 "twenty US shares"; P26 "the RSI (14 days) is under 30"

## Verify
```bash
python -m unittest discover -s tests
python -m app planted dip
```

## Notes
- **Tried before this spec, 29 Dec 2026** (`python checks/pass_mark_dip.py`): on these seeds the
  worthless idea passed once in 100 and 24 sets reached the newer prices; the tuned one never
  passed and 54 reached them; the good one passed 100 times. On 1,000 sets: 14, 9 and 977. The
  lines printed above are from that trial.
- The app rounds to the cent and the trial did not, and the trial ran no check for a future price,
  so a count may differ by one or two. A larger difference means the code and the trial disagree:
  find which is wrong. Do not move a seed or a mark to make a count fit.
- **Stop and ask:** if a mark is missed with code that matches the trial, the workflow or the pass
  mark is wrong. That is a change of `plan.md`, not a patch.
- **Known limit:** the good idea's effect is strong (Day 4's Notes). The planted ideas test the
  workflow, not the market (`plan.md`, "What can go wrong").
- This is the slowest Day: 300 price sets, the tuned idea with 27 tries each. With the trial's code, the checks for a future price alone take about five minutes on one core
  (478 checks of 14 runs each), and the 2,700 tuned tries two more. The sets do not depend on each
  other and may run side by side; the counts must not depend on the order. Work out the 300 runs
  once for the class, and say in Track A's PR how long `PlantedTest` takes in CI: the kit runs
  every break twice. Over ten minutes there, stop and ask.
- `whole_history_high.py` and `centred_average.py` are mistakes from freqtrade's folder of
  strategies that cheat on purpose, written again; no code is copied.
- **Hand-off** H06.1 → the maintainer: with the download's report at `no gaps` (H03.1), run the
  first real idea on real prices, in a home outside the repository:
  `python -m app idea propose ideas/bbrsi.json --home <home>`, then `approve`, `try`, `lock` and
  `final` with `--prices <the folder of real prices>`. Between its lock and its final test `strategies/bbrsi.py` must not change by one
  letter, or the idea is refused for good. Phase 1 is done when BBRSI has a verdict;
  whatever the verdict is, it does not show whether the workflow works.
- **Hand-off** H06.2 → Phase 5: the five planted ideas for pairs and for trend.
