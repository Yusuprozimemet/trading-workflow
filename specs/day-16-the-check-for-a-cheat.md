# Day 16 — The check for a cheat

**Phase:** 7 · **Depends on:** Day 15 · **Expected PRs:** 5

## Goal
A strategy that uses a later price only rarely, or only on the newer prices, is refused, so that BBRSI's
one opening of the currencies' newer prices cannot be given to a cheat.

## In scope
- `app/future.py`: the check also tests every day whose decision opened a trade.
- `app/ideas.py`: `final` runs the check on the newer prices, after it has opened them.
- `planted/rare_rise.py`: a planted cheat that acts rarely, and its line in `planted dip`.
- `app/planted.py`, `app/planted_pairs.py`, `app/planted_trend.py`: which runs take the whole check.
- `tests/shards.py` and `.github/workflows/tests.yml`: a shard for the whole check.

## Out of scope
- The currencies: their rates, dates, cost, count for the limit for luck, and planted ideas — Day 17,
  [its spec](day-17-the-currencies.md). One Day could not hold both in 24 criteria.
- The trend idea on currencies — the maintainer, after BBRSI's verdict (H17.2).
- Any change to the days and the messages of today's check.

## Decided by the maintainer
On 2 Jan 2027, before this spec was written:
- **H10.4, yes:** the check also tests every day that opens a trade, and a planted cheat that acts rarely must be refused.
- **H10.5, yes:** the final test runs the check too. A refusal there uses up the idea's one opening of the newer prices.
- **The split:** the check for a cheat in Day 16, the currencies in Day 17.

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | the check on the days that open a trade: C16.2, C16.3, C16.12 |
| B | | who takes the whole check, the rare cheat, and its shard: C16.1, C16.4–C16.6, C16.10, C16.11 |
| C | | the check in the final test: C16.7–C16.9 |

In Track A `every_opening` is false unless asked for, so nothing else changes; Track B makes it true, with the exceptions below.

New tests live in `tests/test_opening_days.py` (Tracks A and B) and `tests/test_final_check.py` (Track C). In the second, every
try and lock, and the `final` of any other idea, passes `every_opening=False`: only the cheat's own `final` takes the whole check,
or shard 1 would gain over 4 minutes.

## The check, exactly

**The days.** `uses_the_future(strategy, prices, settings=None, first=None, every_opening=True)` runs today's
check first, unchanged, so its reasons keep their words. When that finds nothing and `every_opening` is true,
it runs the strategy with the tester from `first` on, and takes the days named `decided` in the trades, oldest
first, each once. On those days it runs the same two parts: later prices doubled and halved, then prices taken
away. The reason keeps its form. `_opening_days(strategy, prices, settings, first)` gives those days as row numbers.
It is not called when `every_opening` is false.

**Why all three runs on those days.** A cheat that *skips* a buy when the price will fall looks honest on
the day it does buy once the later prices are taken away; halving them shows it (C16.2).

**The workflow.** `try_older`, `lock` and `final` take `every_opening=True` and hand it on. `try` and `lock`
check the older prices, as today. No word of the command line turns it off.

**The final test.** The order is: today's refusals, the fingerprint, the `opened` line, the check, the test.
The check is handed the locked settings, every price up to the last newer day, and `first` the first newer day. A reason
records `refused` and raises `<name> was refused: <reason>`, as `lock` does. There is then no `verdict` line
and no `final.json`, and the idea counts as opened for the limit of the next one. A strategy that raises an error inside the
check, or a check that is stopped halfway, leaves the idea `opened, no verdict`, as C05.16 has it for the test.

**The rare cheat.** `planted/rare_rise.py`: it buys a share that fell more than 3% in a day, but only when the
day after tomorrow closes above tomorrow; it sells every day. `SETTINGS` is `{"fall": 0.03}`. `cheat` runs it on
`invent(1019, "random")`, where today's check finds nothing, neither on the older prices nor on all of them; the other
three cheats keep `invent(1000, "random")`.

**Where the whole check runs.** Every command and every call that says nothing takes it. The planted sets,
300 of each kind, and `changed_after_its_lock` pass `every_opening=False`: see the cost in the Notes. In their
place one good set of each kind, seed 5000, takes it the whole way (C16.5), in a shard of its own, the three in
processes side by side.

Earlier tests whose strategies are honest do without it: `tests/nine_days.py` gives a `setUpModule` and a `tearDownModule`
that put a function giving no day in place of `app.future._opening_days`, and each such file holds
`from tests.nine_days import setUpModule, tearDownModule  # noqa: F401`. Counted by the spec-auditor:
`test_chart`, `test_ideas`, `test_final`, `test_cut_off`, `test_future`, `test_macd`, `test_trend_idea`, `test_pairs_idea`, `test_pairs_rule`, `test_steady_chart`,
`test_chart_page`, `test_chart_data`, `test_chart_dates`, `test_rsi_browser`, `test_rsi_panel`, `test_browser`, `test_figure`, `test_panel`,
`test_buttons`, `test_trades`. Nothing else in them changes. `tests.test_future.CommandTest.test_future` starts the app in a process of
its own, which the stand-in does not reach: it takes the whole check, and moves to shard 4, the shortest.

**Earlier tests and breaks.** Track B edits two tests of `PlantedCommandTest` and their stand-in results: `test_seven_lines`, which becomes
`test_eight_lines`, and `test_a_wrong_answer_fails_the_command`, whose count becomes 8 and whose changed idea stands at index 7, with a wrong case
added for the rare cheat; C06.8 stays in force. A recorded break whose `find` or test name a track changes is re-recorded in
that track's PR: `day-10.json`'s on `_later_prices_changed(*check) or _cut_off(*check)` (Track A); `day-05.json`'s two on the calls of
`uses_the_future`, and `day-06.json`'s "the command's exit 1 for a wrong answer made 1 for a right one" and "a refusal's whole reason
printed" (Track B).

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [ ] C16.1 **new** — `app.planted.cheat("rare_rise.py")` ends `refused`, with a reason that starts with
      `used the future: `, no try and no opening. Red today: the file does not exist; with it, the
      idea ends `pass`.
      Test: `RareCheatTest.test_the_rare_cheat_is_refused`
      Plan: N02 "every day that opens a trade"; P05 "Refused, with the reason"
- [ ] C16.2 **new** — One share of 100 weekdays from 2024-01-01, at 100.00 for 50 days and at 90.00 after; a
      strategy that buys after a fall of more than 3%, unless the close two days on is more than 1% lower, and
      sells every day. The check, asked with `every_opening=True`, gives `used the future: the decision to buy AAA on 2024-03-11 changes when later
      prices are halved`. Red today: `None`.
      Test: `OpeningDaysTest.test_a_skipped_buy_is_caught_by_halving`
      Plan: N02 "every day that opens a trade"
- [ ] C16.3 **new** — `_opening_days` for `tests/strategies/listed.py` on a hand-made price set gives exactly the
      rows of the `decided` days of the tester's trades, in order and each once; with `first`, only those
      of trades opened from that day on; a buy of a share already held, and a buy
      decided on the last two days, give none. For `tests/strategies/listed_short.py` a short sale's day is among them. Red today: there is no such function.
      Test: `OpeningDaysTest.test_the_days_that_open_a_trade`
      Plan: N02 "every day that opens a trade"
- [ ] C16.4 **new** — On a folder saved from `invent(1019, "random")`, `python -m app future planted/rare_rise.py`
      prints one line that starts with `used the future: ` and exits 1, and `idea try` of an approved
      card on that file prints `<name> was refused: used the future: ` and the rest, and exits 1. Red
      today: `no future price used`, and a try.
      Test: `RareCheatTest.test_the_commands_refuse_it`
      Plan: N02 "every day that opens a trade"; P44 "the planted cheating idea must be refused"
- [ ] C16.5 **new** — The good dip, pairs and trend ideas on their set of seed 5000, run the whole way with
      the whole check, each end `pass`; the test counts at least 30 days that open a trade for each. Red today:
      `_walk` takes no `every_opening`.
      Test: `WholeCheckTest.test_the_good_ideas_pass_it`
      Plan: N02 "every day that opens a trade"; P04 "Pass, in at least 95 of 100"
- [ ] C16.6 **new** — With a stand-in for `app.ideas.uses_the_future` that records what it is handed: `one_set` of
      each kind hands `every_opening` false, `cheat` hands it true, and `idea try` and `idea lock` from the command line
      hand it true. No command has an option with `opening` in its name.
      Red today: it is never handed.
      Test: `WholeCheckTest.test_who_takes_the_whole_check`
      Plan: N02 "every day that opens a trade"
- [ ] C16.7 **new** — A copy of BBRSI that, from row 2,304 on, buys only when the day after tomorrow closes above
      tomorrow, is tried and locked on `invent(5000, "dip")`; `final` then raises `<name> was refused: used the
      future: ` and the rest. The record ends `opened`, `refused`; there is no `verdict` line and no
      `final.json`. Red today: the verdict is `pass`.
      Test: `FinalCheckTest.test_a_cheat_on_the_newer_prices_is_refused`
      Plan: N03 "The final test runs the same check on the newer prices"
- [ ] C16.8 **new** — After C16.7's refusal, a second `final` of that idea is refused and adds no line; `idea
      list` shows it as refused with its reason; its page shows that reason and no verdict; and the next
      idea's `opened` line holds the limit 0.025. Red today: that idea has a verdict.
      Test: `FinalCheckTest.test_the_refusal_uses_the_opening`
      Plan: N03 "a refusal there uses up the idea's one opening"
- [ ] C16.9 **new** — With a stand-in that records, `final` of the locked BBRSI calls the check once, after the
      `opened` line is written, with the locked try's settings (`rsi_buy` 35), 2,869 days and `first`
      2024-11-01; `every_opening` is true from the command line and false from `one_set`. When the stand-in gives `None`, the
      verdict on `invent(5000, "dip")` is what `a26204d` gives: `pass`, 99 trades, above holding 3874.37, with costs doubled 3688.97,
      holding 2402.64, limit 0.05. Red today: `final` never calls it.
      Test: `FinalCheckTest.test_what_the_final_check_is_handed`
      Plan: N03 "The final test runs the same check on the newer prices"
- [ ] C16.10 **new** — With C06.7's stand-in results and the rare cheat's, `main(["planted", "dip"])` prints
      C06.7's lines, with `cheating, rare_rise.py: refused: used the future` after the third cheat's, and returns
      0. Red today: seven lines.
      Replaces: C06.7 — was: it prints exactly seven lines, with three cheats
      Test: `PlantedCommandTest.test_eight_lines`
      Plan: P19 "The five planted ideas get the right answers"; N02 "every day that opens a trade"
- [ ] C16.11 **hold** — The planted sets keep their answers, for each of the three kinds: the worthless and the tuned not a
      pass in at least 95 of 100, the good a pass in at least 95. Track B breaks it once: `the_limit = limit(before)` in
      `app/ideas.py` made `the_limit = 1.0`, which `PlantedTest.test_worthless_does_not_pass` reports (90 of 100). The pairs and trend sets
      do not see that break: they rest on those recorded in `day-11.json` and `day-12.json`.
      Test: `PlantedTest.test_worthless_does_not_pass`, `PlantedTest.test_tuned_does_not_pass`, `PlantedTest.test_good_passes`, and
      the tests of the same three names in `PlantedPairsTest` and `PlantedTrendTest`
      Plan: P02 "Not a pass, in at least 95 of 100"; P49 "gets them right"
- [ ] C16.12 **hold** — The reasons that `tests/test_future.py` and `tests/test_cut_off.py` pin keep their words and their days.
      Track A breaks it once: the word "doubled" made "twice as high", which the two tests of `FutureTest` report. `CutOffTest`'s does not see it:
      it rests on `day-10.json`'s "the cut-off finds nothing".
      Test: `FutureTest.test_tomorrows_price_is_caught`, `FutureTest.test_the_order_of_the_reason`, `CutOffTest.test_three_cheats_that_compare_shares`
      Plan: P29 "Run the test again with every price after a day changed"

## Verify
```bash
python -m unittest discover -s tests -p "test_opening_days.py"
python -m unittest discover -s tests -p "test_final_check.py"
python -m unittest discover -s tests -p "test_future.py"
```

## Notes
- **What the check costs,** measured on 2 Jan 2027 with the code of `a26204d` and the rule above, seconds for
  one check: BBRSI on the twenty shares' older prices 32 (141 opening days, random) and 62 (271, dip), where
  H10.4 said about 37; MACD 104 (1,140); pairs 24 (328); BBRSI on nine invented currencies 8 and 13. Today's
  check takes 0.5 to 2. BBRSI's check in the final test takes about 18 on shares.
- **What it would add to CI** if every planted set took it: about 20 hours of one processor core a run, reckoned from the times above, and up to
  two more in the other tests. So CI runs it on one good set of each kind, about 4 minutes for the slowest, MACD, in a shard
  of its own. CI stops a shard at 8 minutes. Track B writes the shard's time in its PR and Track C, which adds the
  final test's check, writes it again; over 6 minutes, the session stops and asks.
  The sets repeat one honest file on other prices, so what is lost is small; a real run always takes the whole check.
- **Tried before it was written,** outside the repository: the rare cheat on seeds 1000 to 1099 got through today's check
  in 25 sets, each ending `pass`; with the opening days it was refused in all 100. C16.2's and C16.7's results above are from a run.
- **Known limit.** The check proves nothing about days on which a trade is not opened. A cheat that only
  chooses when to *sell*, or that skips a buy by comparing two later prices with each other, can still pass.
- **Hand-off** H16.1 → the maintainer, before BBRSI's final test: whether the days that close a trade are tested too.
  It about doubles the time of a check.
- **Hand-off** H16.2 → Day 17: nine currencies, their dates, cost and count; what C16.9 pins for the shares'
  dates becomes the market's. The rare cheat needs a fall of more than 3% in a day, which random currencies never have: C17.19 gives it `dip` prices.
- **Assumed** — nothing of `gh`, `git` or the system beyond what Days 1 to 15 use.
- **Takes up** H10.4 (C16.1–C16.6), H10.5 (C16.7–C16.9) and finding 3 of #222.
- **Defect** D16.1 — found: auditor · at: audit · cause: spec · made: Day 16 · catchable: auditor · C16.4's command already refused the rare cheat on the set first chosen (seed 1001), since a folder with `invented.txt` is not cut; now seed 1019; fixed before the spec's PR.
- **Defect** D16.2 — found: auditor · at: audit · cause: spec · made: Day 16 · catchable: auditor · C16.6 asked Track A for a call of the check that only the last track builds; fixed before the spec's PR.
- **Defect** D16.3 — found: auditor · at: audit · cause: spec · made: Day 16 · catchable: auditor · C06.8's test, five recorded breaks and ten test files that run the check were not named; fixed before the spec's PR.
- **Defect** D16.4 — found: auditor · at: audit · cause: spec · made: Day 16 · catchable: self · the Notes said CI stops a shard at 10 minutes, the dashboard job's limit; it is 8; fixed before the spec's PR.
- **Defect** D16.5 — found: auditor · at: audit · cause: spec · made: Day 16 · catchable: self · the one `hold` named no test and no break, and C16.9 compared the code with itself; fixed before the spec's PR.
- **Defect** D16.6 — found: auditor · at: recheck · cause: spec · made: Day 16 · catchable: auditor · `test_chart` was missing from the files that need the stand-in, whose import line would have failed the style check; fixed before the spec's PR.
- **Defect** D16.7 — found: auditor · at: recheck · cause: spec · made: Day 16 · catchable: auditor · the breaks of C16.11 and C16.12 were not said to bite on some of the tests they name only; fixed before the spec's PR.
