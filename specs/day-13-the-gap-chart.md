# Day 13 — The chart of a pair's gap

**Phase:** 5 · **Depends on:** Day 12 · **Expected PRs:** 5

## Goal
The drawing of a share of a pairs idea shows, under the price, the gap of its pair with its
average and both bands, and a mark where each trade opened and closed, a short sale's at the day
it was sold and the day it was bought back.

## In scope
- `app/strategy.py`: a strategy file may name `PANEL`, the indicators drawn under the price.
- `strategies/pairs.py`: `gap`, `average`, `upper` and `lower` as indicators, and its `PANEL`.
- `app/chart.py`: the marks of a short sale, and a colour for each name of `PANEL` in `colours`.
- `app/figure.py`: the second panel, its marks, its two values and its legend.
- `app/drawings.py`: for a strategy with a `PANEL`, a drawing of a share is worked out on the
  prices of all the card's shares, in the card's order, as the idea's run saw them, so that a
  share of a pair is drawn with its partner; a strategy with no `PANEL` loads the one share drawn,
  as today, so a dip idea's drawing still answers 200 when another share's file is missing. Today `_drawing_text` loads the one share, `strategies/pairs.py` refuses one column,
  and every drawing of a pairs idea answers 500 (Notes).

## Out of scope
- A panel for BBRSI's RSI or for the MACD line: naming `PANEL` in `strategies/bbrsi.py` or
  `strategies/macd.py` changes the fingerprint of an idea locked on it — a later Day, before
  any idea is locked on the file, or never.
- Both shares of a pair on one drawing: each share keeps its own, with the pair's gap under it.
- The portfolio and the daily report — Phase 6. Fake money — Phase 3 (H08.2).

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | `PANEL`, the gap as indicators, and a short sale's marks: C13.1–C13.3, C13.8, C13.10 |
| B | | the panel in the frame, and the `PANEL` colours in `chart.colours`: C13.4–C13.6, C13.9, C13.11 |
| C | | a pairs idea's drawings through the server: C13.7 |

Every new test of the Day, the holds' included, lives in `tests/test_panel.py`. Tracks A and B add their hold (C13.10, C13.11) first,
green, and break it once.

**Earlier breaks these tracks rewrite.** Each track re-records, or retires with `break.py
--retire`, in its own PR every recorded break whose find it rewrites:
- Track A: `specs/breaks/day-08.json`'s `("exit", trade["sold"], trade["sold_at"])` in
  `app/chart.py`; `specs/breaks/day-11.json`'s `win.std(2, ddof=1)`,
  `average[days - 1 :] = win.mean(2)`, `return _pair(below, above)` and `return _pair(cheap, dear)`
  in `strategies/pairs.py`.
- Track B: `specs/breaks/readable-page.json`'s `("#c98a1b", "#4a90e2")` in `app/chart.py` and its
  two `PLOT_WIDTH, PLOT_HEIGHT = 90, 36, 500, 226` in `app/figure.py`, if its edit moves them;
  `specs/breaks/day-09.json`'s finds in `app/figure.py` (`kinds = ["price", *strategy.chart]`,
  `out.append("</svg>\n")` and the others) that its edit moves.
- Track C: `specs/breaks/day-09.json`'s `("days", "trades")` in `app/drawings.py`, if its edit
  moves it.

## The drawing, exactly

**The file.** A strategy file may define `PANEL`, a list of names of indicators. `load` gives
them as the new field `panel` of a `Strategy`, its last field, with the default `[]`, so the five
places that build a `Strategy` from six values still build one (D13.1); a file without `PANEL`
gives `[]`. `load` refuses a `PANEL` that is not a list of texts:
`<file>: PANEL must be a list of names`. It checks the type only, as it does not check `CHART` at
all: a name the file's `indicators` does not give fails when the share is drawn, as a wrong `CHART`
name does today.

**The gap as indicators.** `strategies/pairs.py`'s `indicators` gives four arrays of one column
a share, the two shares of a pair holding the same numbers: `gap`, `average`, and `upper` and
`lower`, the average plus and minus `wide` deviations; a day before the `days`-th has no value
for the last three. `PANEL = ["gap", "average", "upper", "lower"]`. Its decisions stay the ones
of Day 11, written with these four: dear is `gap` above `upper`, cheap is `gap` under `lower`.

**A short sale's marks.** In `chart.svg`, a trade whose `side` is `short` has its `entry` mark
on the day it was sold, at the close it was sold at (`sold_at`), and its `exit` mark on the day it
was bought back, at the close it was bought back at (`bought_at`). A trade with `side` `long`, or
with no `side` (a record written before Day 10), is marked as today.

**The panel.** For a strategy with a `PANEL`, `figure.framed` gives a root with the `viewBox`
`0 0 640 480` and a ground 480 high; the title, the plot, the days and the closes are Day 9's as
built (the plot at x 90, y 36, 500 wide, 226 high, after `specs/changes/readable-page.md`), and
under the plot:

- `<svg class="panel" x="90" y="300" width="500" height="120" viewBox="0 0 <days − 1> 400"
  preserveAspectRatio="none" overflow="visible">`, so a day of the gap stands under the same day
  of the price, with one `<polyline>` for each name of `PANEL`, its class the name, its `stroke`
  the name's colour in `chart.colours`, placed between the highest and the lowest value any of
  them has on the test's days, as the plot places the price; a day with no value has no point;
- in it, an `entry` and an `exit` mark for each trade of the share, on the trade's two days,
  at the place of the first `PANEL` line on that day, with the `data-day` of the plot's mark; a
  day on which the first line has no value has no mark in the panel (for pairs it cannot happen:
  a trade opens only once `upper` has a value);
- two `<text class="level">` at `x="84"`, `text-anchor="end"`, as the closes are: the panel's
  highest value at `y="300"` and its lowest at `y="420"`, four decimals each;
- the legend in two rows under the panel: the first Day 9's (`price`, then `entry` and `exit`
  when the share has a trade), its keys at `y="433"` and its texts at `y="445"`; the second each
  name of `PANEL`, its keys at `y="455"` and its texts at `y="467"`; both rows from x 90, a step
  of 100 as Day 9's. No text of the drawing reaches past x 640 (measured as
  `tests/test_reading.py` measures, 0.62 of the size a character).

`chart.colours` gives each name of `PANEL` a colour of its own, none the price's or a mark's.
A strategy with no `PANEL` is drawn as Day 9 draws it, `0 0 640 320`, its legend at y 297 to 309.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [x] C13.1 **new** — `load` gives `panel` as `[]` for `strategies/bbrsi.py`,
      `strategies/macd.py` and `tests/strategies/listed.py`, and as the four names for
      `strategies/pairs.py`; a file whose `PANEL` is the text `gap` is refused with
      `<file>: PANEL must be a list of names`. Red today: a `Strategy` has no `panel`.
      Test: `PanelFileTest.test_the_panel_of_a_file` and
      `PanelFileTest.test_a_panel_that_is_no_list` in `tests/test_panel.py`
      Plan: P24 "A strategy is one small file"
      Evidence: `PanelFileTest.test_the_panel_of_a_file` and `PanelFileTest.test_a_panel_that_is_no_list` (#193), seen red first on `main`'s code (`AssertionError: False is not true : a Strategy has no panel`).
      broken: C13.1 a PANEL list of numbers accepted → AssertionError: ValueError not raised : PANEL = [1]
- [x] C13.2 **new** — On the hand pair of Day 11 (`days` 3, `wide` 1.0), `strategies/pairs.py`'s
      indicators on day 4 are `gap` 0.0953, `average` 0.0318, `upper` 0.0868 and `lower`
      −0.0233, to four decimals, the same for `AAA` and `BBB`; `average`, `upper` and `lower`
      have no value on days 1 and 2. Red today: `indicators` gives no `upper`.
      Test: `GapIndicatorsTest.test_the_hand_pair` in `tests/test_panel.py`
      Plan: P53 "more than 2 standard deviations from the average of the last 60 days"
      Evidence: `GapIndicatorsTest.test_the_hand_pair` (#193), seen red first on `main`'s code (`AssertionError: False is not true : indicators gives no upper`).
      broken: C13.2 the lower band half a deviation wider → AssertionError: '-0.0508' != '-0.0233'
- [x] C13.3 **new** — For the hand trade of Day 10 (`ShortSaleTest.test_the_hand_trade`'s record)
      drawn for `AAA`, `chart.svg` puts the `entry` mark at `cx` 1.00 with `data-day` 2024-01-03,
      and the `exit` mark at `cx` 4.00 with 2024-01-08; with the trade's `bought_at` set to `55.00`
      in the record, the `exit` mark's `data-close` is `55.00` and the `entry` mark's `50.00`.
      Red today: the `entry` mark stands at `cx` 4.00, the day the share was bought back, and
      carries `bought_at`.
      Test: `ShortMarksTest.test_a_short_sale_opens_where_it_was_sold` in `tests/test_panel.py`
      Plan: P56 "The chart of the gap with entry and exit marks"
      Evidence: `ShortMarksTest.test_a_short_sale_opens_where_it_was_sold` (#193), seen red first on `main`'s code (`AssertionError: False is not true : the entry mark is at cx 4.00`). #193 also re-recorded Day 8's break on the swapped line (`an exit mark carrying the close bought`, in `specs/breaks/day-08.json`).
      broken: C13.3 a short sale marked as a long one → AssertionError: False is not true : the entry mark is at cx 4.00
- [x] C13.4 **new** — For the hand pair run with `strategies/pairs.py` at
      `{"days": 3, "wide": 1.0}` and drawn for `AAA`, the framed drawing's root has the
      `viewBox` `0 0 640 480` and its ground is 480 high; its panel has the attributes of "The
      panel" with the `viewBox` `0 0 7 400`, and four lines classed `gap`, `average`, `upper` and
      `lower`, `gap` with 8 points and the others with 6, each point within 0.01 of the place of
      its indicator between the panel's highest and lowest value, each line's `stroke` its name's
      colour in `chart.colours`, the four colours different. Red today: no drawing has a panel.
      Test: `PanelTest.test_the_four_lines` in `tests/test_panel.py`
      Plan: P48 "the chart of a pair's gap"
      Evidence: `PanelTest.test_the_four_lines` (#197), seen red first on `main`'s code (`AssertionError: [] is not true : no drawing has a panel`).
      broken: C13.4 two panel lines in one colour → AssertionError: 3 != 4
- [x] C13.5 **new** — For the final test of the pairs idea on `invent_pairs(5000, "good")`
      drawn for `S01`, the panel has as many `entry` marks and as many `exit` marks as the
      record has trades of `S01`; in the order of their `cx` they alternate, an `entry` first;
      each stands within one unit of the `gap` line's point on its day, and its `data-day`
      equals the day its trade opened, or closed, character for character. The same holds for
      `S02`. Red today: no drawing has a panel.
      Test: `PanelTest.test_a_mark_for_every_trade` in `tests/test_panel.py`
      Plan: P56 "The chart of the gap with entry and exit marks is the model for the dashboard."
      Evidence: `PanelTest.test_a_mark_for_every_trade` (#197), seen red first on `main`'s code (`AssertionError: [] is not true : no drawing has a panel`).
      broken: C13.5 the panel's marks on the average, not the gap → AssertionError: 62.5 not less than or equal to 1.0
- [x] C13.6 **new** — The same drawing's legend reads `price`, `entry`, `exit`, `gap`,
      `average`, `upper`, `lower`, in that order, the first three at `y` 445 and the last four at
      `y` 467; no text of the drawing lies outside x 0 to 640 as `tests/test_reading.py`'s `_span`
      measures it; its two `level` texts are the highest and the lowest value of the four lines
      on the test's days, four decimals each, at `y` 300 and 420. Red today: no drawing has a
      `level` text.
      Test: `PanelTest.test_the_legend_and_the_levels` in `tests/test_panel.py`
      Plan: P48 "the chart of a pair's gap"
      Evidence: `PanelTest.test_the_legend_and_the_levels` (#197), seen red first on `main`'s code (`AssertionError: [] is not true : no drawing has a level text`).
      broken: C13.6 the panel's names on the first legend row → AssertionError: Lists differ: ['445', '445', '445', '445', '445', '445', '445'] != ['445', '445', '445', '467', '467', '467', '467']
- [x] C13.7 **new** — Through `serve --prices`, each of the twenty drawings of a pairs idea's
      final test answers 200 with the type `image/svg+xml`, has a panel, holds no `<script` and
      holds `http://` exactly once; the `gap` lines of the two shares of a pair have the same
      points, and those of two shares of different pairs do not. With the partner of a share
      taken out of the prices folder, that share's drawing answers 404, as a missing share does.
      Red today: every drawing answers 500 with `pairs needs an even number of shares, not 1`.
      Test: `PairsDrawingTest.test_every_share_of_a_pairs_idea` and
      `PairsDrawingTest.test_a_missing_partner` in `tests/test_panel.py`
      Plan: P48 "the chart of a pair's gap"; P12 "stay on this computer"
      Evidence: `PairsDrawingTest.test_every_share_of_a_pairs_idea` and `PairsDrawingTest.test_a_missing_partner` (#198), seen red first on `main`'s code (`AssertionError: False is not true : the drawing S01 answers 500: pairs needs an even number of shares, not 1`). In scope's promise for a dip idea is held by `DipDrawingTest` (#198), a hold no criterion names, broken once below.
      broken: a PANEL strategy's drawing loads only the share drawn → AssertionError: False is not true : the drawing S01 answers 500: pairs needs an even number of shares, not 1
      broken: a missing partner is not answered 404 → AssertionError: the drawing S01 answers nothing: RemoteDisconnected
      broken: a strategy with no PANEL loads all the card's shares → AssertionError: False is not true : a dip drawing answers 404 without S02: not found
- [x] C13.8 **hold** — The pairs rule decides what it decided on Day 11:
      `tests/test_pairs_rule.py` passes unedited with the four indicators and `PANEL` in
      `strategies/pairs.py`. To break: in `strategies/pairs.py`, build `upper` with `wide` + 0.5;
      `PairsRuleTest.test_dear_and_cheap`, run alone on Track A's code, fails on day 4.
      Plan: P52 "buy the cheap one and sell the dear one for the same amount"
      Evidence: `tests/test_pairs_rule.py` unedited since Day 11 (#193 does not touch it) and green in CI on #193, #197 and #198.
      broken: C13.8 the upper band half a deviation wider → AssertionError: False is not true : False != True
- [x] C13.9 **hold** — A dip idea's drawing is Day 9's: `tests/test_chart.py`,
      `tests/test_figure.py` and `tests/test_reading.py` pass unedited. To break: in
      `app/figure.py`, give every drawing the `viewBox` `0 0 640 480` on the root's line as
      Track B leaves it (Track B records the break on that line); run on
      `FigureTest.test_the_plot_is_the_drawing` alone, it fails with
      `'0 0 640 480' != '0 0 640 320'`.
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
      Evidence: `tests/test_chart.py`, `tests/test_figure.py` and `tests/test_reading.py` unedited by the Day's three track PRs and green in CI on each.
      broken: C13.9 every drawing 480 high → AssertionError: '0 0 640 480' != '0 0 640 320'
- [x] C13.10 **hold** — A record whose trades have no `side` is marked as Day 8 marks it: with
      `side` taken out of the hand trade's record, the `entry` mark stands at `cx` 4.00 and the
      `exit` at 1.00, as today. Added green by Track A before its code. To break: in
      `app/chart.py`, read the side as `trade["side"]` where Track A reads it with `.get`; the test fails with
      `KeyError: 'side'`. Track A records the find it uses.
      Test: `ShortMarksTest.test_a_record_without_sides` in `tests/test_panel.py`
      Plan: P56 "The chart of the gap with entry and exit marks"
      Evidence: `ShortMarksTest.test_a_record_without_sides` (#193), green on `main` before Track A's code.
      broken: C13.10 a record without sides read as if it had one → FAILED (errors=1)
- [x] C13.11 **hold** — The drawing of a strategy with no `PANEL` (BBRSI's) has no element
      classed `panel` and the `viewBox` `0 0 640 320`. Added green by Track B before its code.
      To break: in `app/figure.py`, draw the panel whatever the strategy's `panel`; the test, which
      asserts there is no element classed `panel` before it reads the `viewBox`, fails on that
      element. Track B records the find it uses.
      Test: `PanelTest.test_no_panel_without_the_name` in `tests/test_panel.py`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
      Evidence: `PanelTest.test_no_panel_without_the_name` (#197), green on `main` before Track B's code.
      broken: C13.11 the panel drawn whatever the strategy's PANEL → AssertionError: Lists differ: ['panel'] != []

## Verify
```bash
python -m unittest tests.test_panel tests.test_pairs_rule tests.test_chart tests.test_figure tests.test_reading
```

## Notes
- Written on 31 Dec 2026 with Days 9 to 12; read against the code by the spec-auditor at the
  start of the Day, and fixed in the spec-change PR (the Defect lines below).
- **Who looks at the picture (H13.4).** Before Track C's PR is opened, the main session runs
  `serve --prices` on invented pairs prices and attaches to the PR the served
  `/idea/<pairs>/final/S01.svg` (GitHub shows an SVG as a picture) and the idea's page as a
  screenshot where a browser is at hand; the maintainer says in the PR that they looked before
  the merge. The close ticks nothing on it: it records the maintainer's word, or `Not looked at`.
- **Day 11's page served broken drawings.** Since Day 11 every drawing of a pairs idea answered
  500: `app/drawings.py` loads only the share drawn and `strategies/pairs.py` refuses one column.
  No test read a pairs drawing. Track C fixes it (C13.7).
- **Departure, H10.6:** `PANEL` is one more part of a strategy file, where P24 says three; it
  widens Day 10's departure, which the maintainer decides at the stop after this Day
  (`plan.md`). C13.1 quotes P24 with that open.
- Picks up H11.2: `strategies/pairs.py`'s text changes here, so a pairs idea locked before this
  Day is refused as changed, which is the lock doing its work. The real pairs idea is proposed
  after this Day (H11.3).
- **Decided here, not in `plan.md`:** one drawing a share, the pair's gap under each, where the
  notebooks draw one chart a pair; the gap with its average and bands, where one notebook draws
  a z-score with level lines: the gap needs no division, and its bands are the rule itself.
- The notebooks mark every day past a threshold, or only the first mark of each kind; here a
  mark is a trade of the record, so C13.5 counts them against it.
- The hand pair's numbers: the gaps of days 2 to 4 are 0, 0 and 0.09531; their average is
  0.03177 and their deviation 0.05503.
- **Hand-off** H13.1 → Day 13's spec-auditor: what reading did not settle. What `load` does
  today with a `CHART` that is not a list, or that names an indicator the file does not give,
  so that `PANEL` is treated alike; whether a pairs idea's page (Day 9's grid) asks for forty
  drawings where twenty are enough; and Day 9's `figure.framed` as built, which this spec
  knows only from its own spec.
- **Hand-off** H13.3 → Day 13's spec-auditor, from the plan-auditor at the end of Phase 2: "The
  panel" stands on Day 9's frame, which `specs/changes/readable-page.md` (#124) moved. The plot now has
  x 90 and width 500 (`app/figure.py`), so a panel at x 60, 560 wide, puts a day of the gap beside
  the same day of the price. The legend's texts, y 297 to 309, stand inside a panel that begins at y
  300; of C13.6's seven legend texts the last ends at x 748 in a drawing 640 wide; the dark ground
  is 320 high where the drawing becomes 480; and `chart.colours` gives a `PANEL` name no colour.
  `tests/test_reading.py` looks for cut-off texts on BBRSI's drawing only, and C13.9 does not name it.
- **Hand-off** H13.4 → Day 13's spec-auditor, from the agentic-engineering-auditor: Day 9's checks read
  the drawing's text, all passed, and the page still did not read well (#124). Before the close, somebody
  looks at a picture of the gap chart in a browser: say in the spec who does, and when.
- **Hand-off** H13.2 → the maintainer: Day 14 is Phase 5's last Day. After its close come the
  plan-auditor on Phase 5 and the outside review; Phases 3, 4 and 6 have no Day yet.
- **Answered at the spec audit.** H13.1: `load` does not check `CHART` (the text `"gap"` becomes
  `['g','a','p']` and fails at draw time), so `PANEL` is checked for its type only ("The file");
  the grid asks for twenty drawings, the last test's only, and the "all charts" list's forty are
  links in a closed `<details>` that fetch nothing; `framed` as built is in "The panel". H13.3:
  every point confirmed and taken into "The panel", C13.6 and C13.9, except that measured as
  `tests/test_reading.py` measures, `upper` ends at 657.6 and `lower` at 757.6. H13.4: "Who looks
  at the picture" above.
- **Defect** D13.1 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 13 · catchable: spec-change PR · nothing said where `panel` stands in a `Strategy` or that it has a
  default; five places build one from six values (`checks/pass_mark_trend.py`, `tests/test_future.py`,
  `tests/test_cut_off.py` twice, `tests/test_short_sale.py`), where the line first named two.
- **Defect** D13.2 — found: auditor · at: spec-change PR · cause: spec · made: Day 13 · catchable: spec-change PR · C13.7's Red today said "no drawing has a panel"; every pairs drawing answers 500 today, and `app/drawings.py`, which must change, was not in scope.
- **Defect** D13.3 — found: auditor · at: spec-change PR · cause: spec · made: Day 13 · catchable: spec-change PR · two `new` tests, `test_a_record_without_sides` and `test_no_panel_without_the_name`, pass on main; now the holds C13.10 and C13.11.
- **Defect** D13.4 — found: auditor · at: spec-change PR · cause: spec · made: Day 13 · catchable: spec-change PR · "The panel" stood on Day 9's frame as first specified, not as `specs/changes/readable-page.md` left it: panel off the plot by 30, legend inside the panel and past x 640, ground 320 high, no colour for a `PANEL` name, no place for the `level` texts, no `overflow` (H13.3).
- **Defect** D13.5 — found: auditor · at: spec-change PR · cause: spec · made: Day 13 · catchable: spec-change PR · C13.4 did not give the hand pair's settings; with the file's `days` 60 the bands have no point on 8 days.
- **Defect** D13.6 — found: auditor · at: spec-change PR · cause: spec · made: Day 13 · catchable: spec-change PR · C13.3's `data-close` 50.00 was true on main, the trade sold and bought back at the same close; no Test line named its file; C13.9's break would stop applying at Track B; no track was told of the recorded breaks it rewrites (the recheck added `readable-page.json`'s); the recheck found the first In scope line for `app/drawings.py` turned a dip idea's drawing from 200 to 404 when another share's file is missing, and no track owned the `PANEL` colours.
- **Defect** D13.7 — found: driver reviewer · at: spec-change PR · cause: process · made: Day 13 · catchable: spec-change PR · the spec-change PR added C13.10 and C13.11 and left the index in `specs/README.md` at nine criteria for Day 13; now 11. Recounting every row found Day 9's at 12 where its spec holds 13, older than this PR and left for the close (hand-off).
- **Defect** D13.8 — found: track-reviewer · at: Track A brief · cause: process · made: Day 13 · catchable: track-reviewer · the brief re-recorded Day 8's exit break on `closed = (trade["sold"], trade["sold_at"])`, a text absent at Day 8's close, which `break.py` refuses; now on `trade["sold"], trade["sold_at"])`, written once.
- **Defect** D13.9 — found: track-reviewer · at: Track A brief · cause: process · made: Day 13 · catchable: track-reviewer · the brief gave two ways to write `upper`, one with a shared `band` that C13.8's break would widen on both sides; now one line each for `upper` and `lower`, and the break replaces the whole `upper` line.
- **Defect** D13.10 — found: track-reviewer · at: Track A brief · cause: process · made: Day 13 · catchable: track-reviewer · the brief's `panel: list = []` fails ruff's RUF012; now with a `noqa` and its reason.
- **Defect** D13.11 — found: track-reviewer · at: Track A brief · cause: process · made: Day 13 · catchable: track-reviewer · two new tests would have been red on main with an `AttributeError` and a `KeyError`, not the spec's Red today; each now asserts the missing name first, with the spec's words.
- **Defect** D13.12 — found: track-reviewer · at: Track A brief · cause: process · made: Day 13 · catchable: track-reviewer · one seen-red run over three criteria matches `--expect` once over the whole output, and `test_a_panel_that_is_no_list` was red with "ValueError not raised"; now one run per criterion, and that test first asserts the `panel`.
- **Defect** D13.13 — found: review · at: Track A build · cause: process · made: Day 13 · catchable: review · the brief asked for `assertIn` and `assertEqual` on strings, whose failure puts the dict or the diff first, so two seen-red lines did not show the Red today; now `assertTrue` with the message, and the lines read it.
- **Defect** D13.14 — found: track-reviewer · at: Track A diff · cause: implementation · made: Day 13 · catchable: track-reviewer · no test saw `load` refuse a `PANEL` list holding something other than a text: deleting that half of the check left every test green; `test_a_panel_that_is_no_list` now tries `PANEL = [1]` too.
- **Defect** D13.15 — found: CI · at: Track A PR · cause: spec · made: Day 13 · catchable: auditor · every `Test:` line of the Day names `tests/test_panel.py` in backticks before the tests, and `track-red.py` reads each backticked name after `Test:` as a test: "Track tests seen red" on #193 saw C13.1–C13.3's four tests red on eab75f4 and green on the head, then failed "`tests/test_panel.py` matches 0 tests on the head, not one". The criteria's wording changes only in a spec-change PR (`criteria-wording.py`): the nine lines need one, each naming its tests first and the file after the word "in", where `TEST_FIELD` stops reading (hand-off to the maintainer).
- **Departure, Track B:** "In scope" puts the second panel and its marks in `app/figure.py` and gives `app/chart.py` only a short sale's marks and the `PANEL` colours. Track B builds the panel's lines and marks in `app/chart.py` (`panel`, beside `drawn`, sharing its indicators and `_marks`), so the one call of `strategy.indicators(prices.closes, settings)` and the one mark writer that earlier Days' breaks find stay one each; `app/figure.py` frames it. `upper` and `lower` take the colours of a strategy's two bands on purpose: the bands of the gap read as the bands of the price; no strategy has both a `CHART` and a `PANEL` today.
- **Defect** D13.16 — found: track-reviewer · at: Track B brief · cause: process · made: Day 13 · catchable: track-reviewer · C13.11's test as briefed compared the panel elements to `[]`, whose failure prints an element with its memory address, a report no replay repeats; it now compares their classes.
- **Defect** D13.17 — found: track-reviewer · at: Track B brief · cause: process · made: Day 13 · catchable: track-reviewer · the brief listed Day 8's `parts.append("</svg>\n")` among the texts that must stay once in `app/chart.py`; it is absent on main (its entry is pinned to ac4a198), and was dropped from the list.
- **Defect** D13.18 — found: self · at: Track B build · cause: implementation · made: Day 13 · catchable: self · C13.6's test looked the record's days up as dates, where the record gives them as texts; fixed before the test first passed.
- **Defect** D13.19 — found: track-reviewer · at: Track B diff · cause: implementation · made: Day 13 · catchable: track-reviewer · no test sees the panel skip a mark on a day its first line has no value (`app/chart.py`, `if np.isnan(value): continue`), nor the empty-panel guards outside C13.11's break, the legend keys' y 433 and 455, or a fifth `PANEL` name's fallback colour; left untested in this track and named in its PR.
- **Departure, Track C:** the served picture H13.4 asks for is committed as `docs/pictures/day-13-pairs-final-S01.svg`, outside In scope, so the PR can show it; no browser was at hand for the page's screenshot. In scope's promise that a dip idea's drawing still answers 200 when another share's file is missing had no test; it is `DipDrawingTest` in `tests/test_panel.py`, a hold no criterion names, broken once.
- **Defect** D13.20 — found: track-reviewer · at: Track C brief · cause: process · made: Day 13 · catchable: track-reviewer · no test in the brief, nor any before it, held In scope's promise that a dip idea's drawing still answers 200 when another share's file is missing: loading every card's shares for every strategy left every test green; the brief added a hold for it.
- **Defect** D13.21 — found: track-reviewer · at: Track C brief · cause: process · made: Day 13 · catchable: track-reviewer · the brief loaded the strategy file before the check of the share drawn, so a missing share with a broken strategy file would answer 500 where main answers 404; the check of the share drawn now comes first, as on main.
- **Defect** D13.22 — found: self · at: Track C build · cause: process · made: Day 13 · catchable: self · the brief asked the new tests' failure messages to hold the drawing's path; `seen-red.py` refuses a path in a failure line, so the messages name the share.
- **Defect** D13.23 — found: track-reviewer · at: Track C diff · cause: process · made: Day 13 · catchable: track-reviewer · the brief put the dip hold in `tests/test_chart.py`, which C13.9 says passes unedited; it moved to `tests/test_panel.py` as `DipDrawingTest`.
- **Defect** D13.24 — found: track-reviewer · at: Track C diff · cause: implementation · made: Day 13 · catchable: track-reviewer · the break of the missing-partner check reported `FAILED (errors=1)`, which any error in the class matches: the server drops the connection on the `KeyError`; the test now fails on it with `the drawing S01 answers nothing: RemoteDisconnected`.
- **Defect** D13.25 — found: self · at: Track C diff · cause: process · made: Day 13 · catchable: self · the breaks were first run before the track-reviewer's read of the diff, where CLAUDE.md puts that read first; its findings changed two tests and all three breaks were recorded again after them.
- **Closed** on 1 Jan 2027: 11 of 11 ticked, 13 breaks in `specs/breaks/day-13.json` agree with
  the spec's `broken:` lines (`break-lines.py`). C13.8 and C13.9's test files are unedited since
  eab75f4, before the Day's tracks. The close also sets Day 9's row of the specs index to 13
  criteria, the count D13.7 left for it.
- **H13.4, the picture: Not looked at.** #198 carried the served `S01.svg` and asked the
  maintainer to say they looked; no comment says so before its merge.
- **Hand-off** H13.5 → the maintainer: `DipDrawingTest` holds In scope's promise that a dip
  idea's drawing answers 200 with another share's file missing; no criterion names it (the
  track-reviewer's advice on #198). Its break is recorded with C13.7's; whether a criterion binds
  it, and whether `docs/pictures/` keeps the picture, are yours.
- **Defect** D13.26 — found: close · at: close · cause: process · made: Day 13 · catchable: self · Track A recorded no break for the `new` criteria C13.2 and C13.3, so the replay would have left them "holds, never broken"; `pre-push.py`'s "Break lines read as text" failed on the close, and the close recorded both (`C13.2 the lower band half a deviation wider`, `C13.3 a short sale marked as a long one`).
