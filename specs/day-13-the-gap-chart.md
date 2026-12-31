# Day 13 — The chart of a pair's gap

**Phase:** 5 · **Depends on:** Day 12 · **Expected PRs:** 5

## Goal
The drawing of a share of a pairs idea shows, under the price, the gap of its pair with its
average and both bands, and a mark where each trade opened and closed, a short sale's at the day
it was sold and the day it was bought back.

## In scope
- `app/strategy.py`: a strategy file may name `PANEL`, the indicators drawn under the price.
- `strategies/pairs.py`: `gap`, `average`, `upper` and `lower` as indicators, and its `PANEL`.
- `app/chart.py`: the marks of a short sale.
- `app/figure.py`: the second panel, its marks, its two values and its legend.

## Out of scope
- A panel for BBRSI's RSI or for the MACD line: naming `PANEL` in `strategies/bbrsi.py` or
  `strategies/macd.py` changes the fingerprint of an idea locked on it — a later Day, before
  any idea is locked on the file, or never.
- Both shares of a pair on one drawing: each share keeps its own, with the pair's gap under it.
- The portfolio and the daily report — Phase 6. Fake money — Phase 3 (H08.2).

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | `PANEL`, the gap as indicators, and a short sale's marks: C13.1–C13.3, C13.8 |
| B | | the panel in the frame: C13.4–C13.6, C13.9 |
| C | | a pairs idea's drawings through the server: C13.7 |

## The drawing, exactly

**The file.** A strategy file may define `PANEL`, a list of names of indicators. `load` gives them as the new field `panel` of a `Strategy`, the last one and empty when not
given, `[]` for a file without one, and refuses a
`PANEL` that is not a list of texts: `<file>: PANEL must be a list of names`.

**The gap as indicators.** `strategies/pairs.py`'s `indicators` gives four arrays of one column
a share, the two shares of a pair holding the same numbers: `gap`, `average`, and `upper` and
`lower`, the average plus and minus `wide` deviations; a day before the `days`-th has no value
for the last three. `PANEL = ["gap", "average", "upper", "lower"]`. Its decisions stay the ones
of Day 11, written with these four: dear is `gap` above `upper`, cheap is `gap` under `lower`.

**A short sale's marks.** In `chart.svg`, a trade whose `side` is `short` has its `entry` mark
on the day it was sold, at that close, and its `exit` mark on the day it was bought back. A
trade with `side` `long`, or with no `side` (a record written before Day 10), is marked as today.

**The panel.** For a strategy with a `PANEL`, `figure.framed` gives a root with the `viewBox`
`0 0 640 480`; the title, the plot, the days and the closes are Day 9's, and under the plot:

- `<svg class="panel" x="60" y="300" width="560" height="120" viewBox="0 0 <days − 1> 400"
  preserveAspectRatio="none">` with one `<polyline>` for each name of `PANEL`, its class the
  name, placed between the highest and the lowest value any of them has on the test's days, as
  the plot places the price; a day with no value has no point;
- in it, an `entry` and an `exit` mark for each trade of the share, on the trade's two days,
  at the place of the first `PANEL` line on that day, with the `data-day` of the plot's mark;
- two `<text class="level">`: the panel's highest and lowest value, four decimals each;
- the legend's texts, after `exit`: each name of `PANEL`.

A strategy with no `PANEL` is drawn as Day 9 draws it, `0 0 640 320`.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [ ] C13.1 **new** — `load` gives `panel` as `[]` for `strategies/bbrsi.py`,
      `strategies/macd.py` and `tests/strategies/listed.py`, and as the four names for
      `strategies/pairs.py`; a file whose `PANEL` is the text `gap` is refused with
      `<file>: PANEL must be a list of names`. Red today: a `Strategy` has no `panel`.
      Test: `PanelFileTest.test_the_panel_of_a_file` and `PanelFileTest.test_a_panel_that_is_no_list`
      Plan: P24 "A strategy is one small file"
- [ ] C13.2 **new** — On the hand pair of Day 11 (`days` 3, `wide` 1.0), `strategies/pairs.py`'s
      indicators on day 4 are `gap` 0.0953, `average` 0.0318, `upper` 0.0868 and `lower`
      −0.0233, to four decimals, the same for `AAA` and `BBB`; `average`, `upper` and `lower`
      have no value on days 1 and 2. Red today: `indicators` gives no `upper`.
      Test: `GapIndicatorsTest.test_the_hand_pair`
      Plan: P53 "more than 2 standard deviations from the average of the last 60 days"
- [ ] C13.3 **new** — For the hand trade of Day 10 drawn for `AAA`, `chart.svg` puts the
      `entry` mark at `cx` 1.00 with `data-day` 2024-01-03 and `data-close` `50.00`, and the
      `exit` mark at `cx` 4.00 with 2024-01-08; a record whose trades have no `side` is marked
      as Day 8 marks it. Red today: the `entry` mark stands at `cx` 4.00, the day the share was
      bought back.
      Test: `ShortMarksTest.test_a_short_sale_opens_where_it_was_sold` and
      `ShortMarksTest.test_a_record_without_sides`
      Plan: P56 "The chart of the gap with entry and exit marks"
- [ ] C13.4 **new** — For the hand pair run with `strategies/pairs.py` and drawn for `AAA`, the
      framed drawing's root has the `viewBox` `0 0 640 480`; its panel has the attributes of
      "The panel" with the `viewBox` `0 0 7 400`, and four lines classed `gap`, `average`,
      `upper` and `lower`, `gap` with 8 points and the others with 6, each point within 0.01 of
      the place of its indicator between the panel's highest and lowest value. The drawing of a
      strategy with no `PANEL` has no element classed `panel` and the `viewBox` `0 0 640 320`.
      Red today: no drawing has a panel.
      Test: `PanelTest.test_the_four_lines` and `PanelTest.test_no_panel_without_the_name`
      Plan: P48 "the chart of a pair's gap"
- [ ] C13.5 **new** — For the final test of the pairs idea on `invent_pairs(5000, "good")`
      drawn for `S01`, the panel has as many `entry` marks and as many `exit` marks as the
      record has trades of `S01`; in the order of their `cx` they alternate, an `entry` first;
      each stands within one unit of the `gap` line's point on its day, and its `data-day`
      equals the day its trade opened, or closed, character for character. The same holds for
      `S02`. Red today: no drawing has a panel.
      Test: `PanelTest.test_a_mark_for_every_trade`
      Plan: P56 "The chart of the gap with entry and exit marks is the model for the dashboard."
- [ ] C13.6 **new** — The same drawing's legend reads `price`, `entry`, `exit`, `gap`,
      `average`, `upper`, `lower`, in that order, and its two `level` texts are the highest and
      the lowest value of the four lines on the test's days, four decimals each, the highest
      with the smaller `y`. Red today: no drawing has a `level` text.
      Test: `PanelTest.test_the_legend_and_the_levels`
      Plan: P48 "the chart of a pair's gap"
- [ ] C13.7 **new** — Through `serve --prices`, each of the twenty drawings of a pairs idea's
      final test answers 200 with the type `image/svg+xml`, has a panel, holds no `<script` and
      holds `http://` exactly once; the `gap` lines of the two shares of a pair have the same
      points, and those of two shares of different pairs do not. Red today: no drawing has a
      panel.
      Test: `PairsDrawingTest.test_every_share_of_a_pairs_idea`
      Plan: P48 "the chart of a pair's gap"; P12 "stay on this computer"
- [ ] C13.8 **hold** — The pairs rule decides what it decided on Day 11:
      `tests/test_pairs_rule.py` passes unedited with the four indicators and `PANEL` in
      `strategies/pairs.py`. To break: in `strategies/pairs.py`, build `upper` with `wide` + 0.5;
      `PairsRuleTest.test_dear_and_cheap` fails on day 4.
      Plan: P52 "buy the cheap one and sell the dear one for the same amount"
- [ ] C13.9 **hold** — A dip idea's drawing is Day 9's: `tests/test_chart.py` and
      `tests/test_figure.py` pass unedited. To break: in `app/figure.py`, give every drawing
      the `viewBox` `0 0 640 480`; `FigureTest.test_the_plot_is_the_drawing` fails.
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"

## Verify
```bash
python -m unittest tests.test_panel tests.test_pairs_rule tests.test_chart tests.test_figure
```

## Notes
- **Provisional.** Written on 31 Dec 2026 with Days 9 to 12, before `app/figure.py` and
  `strategies/pairs.py` exist. Not read by the spec-auditor: it reads this spec at the start of
  the Day.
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
- **Defect** D13.1 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 13 · catchable: spec-change PR · nothing said where `panel` stands in a `Strategy` or that it has a
  default; `tests/test_future.py` and `checks/pass_mark_trend.py` build one from six values.
