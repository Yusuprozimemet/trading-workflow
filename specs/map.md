# The day specs, and what each serves in the plan

Written on 29 Dec 2026 from [`plan.md`](../plan.md) and its graphs
([`notes/plan-in-graphs.md`](../notes/plan-in-graphs.md)), before any code of the app and before
the repository exists. If they disagree, `plan.md` is right. The map to `plan.md`, the provisional specs and the stopping points moved into
[`README.md`](README.md) when the kit was set up, on 29 Dec 2026: they are kept there.

## Before Day 1: the set-up, not a Day

- The repository, public, and the kit copied into it with its checks required on `main`
  (`plan.md`, "Who builds it").
- `plan.md` gets what the driver reads: which Days make each phase, and its stopping points.
- A folder outside the repository for real prices, the key and the results of real ideas, which
  the driver's sessions cannot read (`plan.md`, rule 5).
- `numpy` in CI. The app needs nothing else.
- An hour `plan.md` asks before Phase 0, to see whether a ready tool for shares (Backtrader, Lean,
  vectorbt) already does the tester's job; and one look, which `plan.md` gives no date, at what the
  Alpaca account says its prices are used for.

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
