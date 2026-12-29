# The day specs, and what each serves in the plan

Written on 29 Dec 2026 from [`plan.md`](../plan.md) and its graphs
([`notes/plan-in-graphs.md`](../notes/plan-in-graphs.md)), before any code of the app and before
the repository exists. If they disagree, `plan.md` is right. When the kit is set up, the three
sections below go into the kit's `specs/README.md`, which has a place for each.

## Map to plan.md

| Days | Phase | Outcome | Status |
|---|---|---|---|
| 1-3 | 0 Tester | Invented prices, the checks of a price set, strategy files, next-day trades and costs, the check for a future price, the download | written |
| 4-6 | 1 Idea workflow | The verdict and the pass mark tried, the idea workflow, the five planted dip ideas, BBRSI's card | written |
| 7-8 | 2 Local dashboard | The page with every idea and verdict, the charts, the buttons to approve or stop | written |
| none yet | 3 Daily run | | no spec |
| none yet | 4 Agents and loop (optional) | | no spec |
| none yet | 5 Pairs and trend checkers | | no spec |
| none yet | 6 Portfolio and daily report | | no spec |

| Day | Spec | Criteria |
|---:|---|---:|
| 1 | [Prices: invented, saved and checked](day-01-prices.md) | 10 |
| 2 | [The tester: strategy files, next-day trades and costs](day-02-the-tester.md) | 13 |
| 3 | [The check for a future price, and the download](day-03-future-and-download.md) | 13 |
| 4 | [The verdict: more than holding, the chance of luck, the pass mark](day-04-the-verdict.md) | 10 |
| 5 | [The idea workflow: card, approval, tries, lock, one final test](day-05-the-idea-workflow.md) | 19 |
| 6 | [The planted ideas, and BBRSI's card](day-06-the-planted-ideas.md) | 10 |
| 7 | [The local page: every idea and every verdict](day-07-the-local-page.md) | 11 |
| 8 | [Charts, and the buttons to approve or stop](day-08-charts-and-buttons.md) | 12 |

**Why Phases 3 to 6 have no spec.** `plan.md` says they are worth building only if the app stays in
use, and that they need not come in number order. Days run in number order, so their numbers wait
for the maintainer's choice at the stop after Day 8. A spec written now would also describe code
that does not exist yet.

[`plan/promises.json`](plan/promises.json) lists 46 commitments of `plan.md`, those of Phases 0 to
2 and the rules. The commitments of Phases 3 to 6 are added with their specs.

## Provisional specs

All eight. None has been read against code, since there is none, and none has been read by the
spec-auditor. Each is read again by the spec-auditor at the start of its Day, as the workflow asks.
Days 5 to 8 lean most on what earlier Days will have built: function names and messages there are
the first things an audit may change.

## Stopping points

- **After Day 3 (Phase 0): the maintainer's download.** The driver's sessions never see real
  prices, so the maintainer runs the download once and reads its report (H03.1). Day 4 does not
  wait for it.
- **Day 4 may stop the work.** It tries `plan.md`'s pass mark for dip ideas with the app's own
  code. If a worthless idea passes too often, or a good one too rarely, `plan.md` changes before
  any other Day.
- **After Day 6 (Phase 1): the maintainer runs BBRSI** on real prices (H06.1).
- **After Day 8 (Phase 2): the main stopping point of `plan.md`.** By then the question "does the
  workflow work?" has an answer. The maintainer decides whether to go on, and with which phase
  (H08.1).

## Before Day 1: the set-up, not a Day

- The repository, public, and the kit copied into it with its checks required on `main`
  (`plan.md`, "Who builds it").
- `plan.md` gets what the driver reads: which Days make each phase, and its stopping points.
- A folder outside the repository for real prices, the key and the results of real ideas, which
  the driver's sessions cannot read (`plan.md`, rule 5).
- `numpy` in CI. The app needs nothing else.
- Two things `plan.md` asks before Phase 0: an hour to see whether a ready tool for shares
  (Backtrader, Lean, vectorbt) already does the tester's job, and one look at what the Alpaca
  account says its prices are used for.

## What these specs decided that plan.md does not say

`plan.md` gives the rules of trading and of the workflow. The specs had to choose the rest, and each
says so in its Notes. The larger choices:

- Python with `numpy`; one file a share holding the closing price only.
- 1,000 a trade, one open trade a share, money rounded half up to the cent.
- The chance of luck is Student's t on daily amounts, as the pairs trial used.
- Holding is given the idea's average amount in the market, pays costs too, and never rebalances.
- The invented good prices: a fall of 10% in a day, three quarters of it back in 10 days.
- The record of ideas is a chain of lines, so a changed line shows.
- Stop, on the page, ends an idea for good and keeps its record.

## Tried while writing the specs

`python checks/pass_mark_dip.py` tries `plan.md`'s pass mark for a dip idea on invented prices,
which `plan.md` lists as not tried. It is a trial, not the app's code; Day 4 does it again with the
app's own tester.

| Planted idea | Price sets | Reached the newer prices | Pass | Not a pass |
|---|---:|---:|---:|---:|
| Worthless | 1,000 | 154 | 14 | 986 |
| Tuned, 27 settings | 1,000 | 491 | 9 | 991 |
| Good | 1,000 | 1,000 | 977 | 23 |

BBRSI made about 44 trades in the newer 26 months on twenty invented shares, 74 with the effect
built in, so the 30 trades of the pass mark are within reach. Assumed, not measured on real shares:
how much a share moves in a day (1.3%), and how strong and how frequent the falls are.
