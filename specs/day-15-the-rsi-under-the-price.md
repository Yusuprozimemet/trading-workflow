# Day 15 — The RSI under the price

**Phase:** 7 · **Depends on:** Day 14 · **Expected PRs:** 5

## Goal
BBRSI's two charts show everything its rule reads: the RSI stands under the price, with a line at each
of the two limits the test used, and the big chart names the lines of each part at its left, so
that nobody takes the price for the RSI.

## In scope
- `app/strategy.py`: a strategy file may name `LEVELS`, the settings drawn as level lines in its panel.
- `app/points.py`: those levels in the data, with the values of the test's own settings.
- `app/drawings.py`: only a pairs idea is drawn on all the card's shares.
- `app/chart.py`, `app/figure.py`: the levels in the small drawing's panel.
- `app/draw.js`: the levels, and the names of each part's lines.
- `strategies/bbrsi.py`: `PANEL` and `LEVELS`, before any real idea is locked on the file.

## Out of scope
- The MACD line under the price: `strategies/macd.py` keeps its text — a later Day, before an idea
  is locked on it, or never.
- Any change to what BBRSI decides — C15.8 holds it.
- Currencies and their prices — Day 16.

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | `LEVELS`, the levels in the data, and a dip drawing from one file: C15.1–C15.3 |
| B | | the levels in the small drawing: C15.4 |
| C | | the big chart's levels and names: C15.7 |
| D | | BBRSI's two lines of text, and the earlier tests they touch: C15.5, C15.6, C15.8–C15.11 |

Until Track D no strategy file names `LEVELS`; Tracks A and B change nothing a reader sees, and Track C only
adds the names of the lines. Their tests use a copy of `strategies/bbrsi.py`, in a temporary folder, with the two lines below added.
New tests live in `tests/test_rsi_panel.py`, the browser's in `tests/test_rsi_browser.py`.

Each copy is made by first removing any `PANEL` and `LEVELS` line; the copy with no `PANEL` has neither.

**Earlier tests Track D edits**, each only where it takes BBRSI for a strategy with no panel:
`FigureTest.test_the_legend` and `test_the_server_sends_the_frame`;
`DrawingTest.test_no_text_is_cut_off` and `test_the_two_bands_differ`;
`PanelFileTest.test_the_panel_of_a_file`; `PanelTest.test_no_panel_without_the_name`;
`BrowserTest.test_the_library_draws_the_data`; `ChartDatesTest.test_the_days_are_not_cut_off`.
What `S-readable-page.1`, `S-readable-page.2` and `S-chart-dates.1` hold stays in force: the legend's texts are compared
within one row, the bands are read from `plot` only, and the page with one pane is drawn from a copy of BBRSI
with no `PANEL`, beside BBRSI's own. `DipDrawingTest` passes unedited.

**Earlier breaks.** These recorded breaks change, and the track named settles each in its own PR:
- Track A re-records `day-13.json`'s "a PANEL strategy's drawing loads only the share drawn" and "a
  strategy with no PANEL loads all the card's shares", whose finds in `app/drawings.py` it rewrites;
- Track C retires `day-14.json`'s "the panel drawn in the price's pane", whose report changes, and would again in Track D.

`day-09.json`'s "a legend without the strategy's lines" stays as recorded: its test draws the copy with no
`PANEL`. The two breaks of `chart-dates.json` report BBRSI's page once it is read first; CI replays a Day's breaks only.

## The drawing, exactly

**The file.** `strategies/bbrsi.py` gains two lines under its `CHART`:

```python
PANEL = ["rsi"]
LEVELS = ["rsi_buy", "rsi_sell"]
```

`LEVELS` is a list of names of settings. `load` gives it as `levels`, the last field of a `Strategy`,
`[]` by default. It refuses one that is not a list of texts with
`<file>: LEVELS must be a list of names`, and a name that is not in `SETTINGS` with
`<file>: LEVELS names <name>, which is no setting`. A file with `LEVELS` and no `PANEL` is refused with
`<file>: LEVELS needs a PANEL`, and a name whose setting is not a finite number (`True` is none) with
`<file>: LEVELS names <name>, which is no number`.

**The data.** For a strategy with `LEVELS`, `points` gives a fourth key, `levels`: for each name in the
file's order, `{"name": <name>, "value": <the test's setting, a number>}`. The settings are the
test's, not the file's: a try with `rsi_buy` 35 has a line at 35. With no `LEVELS` there is no such
key, so C14.3 stands as written.

**One file for a dip idea.** `drawings._read` loads all the card's shares when the card's `kind` is
`pairs`, and the one share otherwise. Until now it asked whether the strategy has a `PANEL`, as its
docstring says: both change. A card of kind `dip` or `trend` on `strategies/pairs.py`, which `propose` accepts, is no
longer drawn: it answers 500 with that file's own `pairs needs an even number of shares, not 1`.

**The small drawing.** In the panel each level is a line of class `limit` from the first day to
the last, `darkgray`, dashed, at its value's place. The values the panel is placed between include
the levels, so a line is never outside it. It has no text of its own and no key in the legend.

**The big chart.** Each level is a price line of the library on the panel's first line, with the
setting's name as its title. At the top left of each part stand the names of that part's lines, each in its
line's colour, by the library's text watermark. `drawn` gains two keys: `levels`, the
`title` and `price` the library gives back for each price line, `[]` when the data has no `levels`, and
`names`, for each part the list of texts handed over.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [x] C15.1 **new** — `load` gives `levels` as `[]` for `strategies/pairs.py`, `strategies/macd.py` and
      `tests/strategies/listed.py`, and as `["rsi_buy", "rsi_sell"]` for the copy of BBRSI. It refuses, each with its
      sentence above: `LEVELS` a text; `LEVELS` `["rsi_low"]`; `LEVELS` with no `PANEL`; and a level whose setting is a
      text, a list, `None`, `True` or an infinite number. Red today: a `Strategy` has no `levels`.
      Test: `LevelsTest.test_the_levels_of_a_file` and `LevelsTest.test_levels_that_are_refused`
      Plan: P24 "A strategy is one small file"
      Evidence: `LevelsTest.test_the_levels_of_a_file` and `LevelsTest.test_levels_that_are_refused` (#224), each seen red first on `main`'s code (`AssertionError: False is not true : a Strategy has no levels`).
      broken: C15.1 a LEVELS setting of True accepted → AssertionError: ValueError not raised : rsi_buy True
      broken: C15.1 a LEVELS list of numbers accepted → AssertionError: '<file>: LEVELS names 30, which is no setting' != '<file>: LEVELS must be a list of names'
- [x] C15.2 **new** — For the copy of BBRSI on `invent(5000, "dip")` and `S01`, `points` gives
      `levels` as 30.0 and 70.0 by their names, and 35.0 and 70.0 for a test run with `rsi_buy` 35;
      for `tests/strategies/listed.py` the data has no key `levels`. Red today: no data has it.
      Test: `LevelsTest.test_the_levels_are_the_tests_settings`
      Plan: N01 "the RSI with its two limits"; P21 "Every number on it matches the record"
      Evidence: `LevelsTest.test_the_levels_are_the_tests_settings` (#224), seen red first on `main`'s code (`AssertionError: False is not true : no data has levels`).
      broken: C15.2 the levels read from the file's settings, not the test's → AssertionError: Lists differ: [{'name': 'rsi_buy', 'value': 30.0}, {'name': 'rsi_sell', 'value': 70.0}] != [{'name': 'rsi_buy', 'value': 35.0}, {'name': 'rsi_sell', 'value': 70.0}]
- [x] C15.3 **new** — With only `S01.csv` in the prices folder, the final test's drawing and data of
      `S01`, of a dip idea on the copy of BBRSI, both answer 200 through `serve --prices`. Red today: both answer
      404, as the copy has a `PANEL`.
      Test: `LevelsTest.test_a_dip_idea_needs_one_file`
      Plan: N01 "the RSI with its two limits"
      Evidence: `LevelsTest.test_a_dip_idea_needs_one_file` (#224), seen red first on `main`'s code (`AssertionError: False is not true : the drawing and the data answer [404, 404]`).
      broken: C15.3 a PANEL strategy drawn on all the card's shares whatever its kind → AssertionError: False is not true : the drawing and the data answer [404, 404]
- [x] C15.4 **new** — The small drawing of C15.2's test has in its `panel` two elements of class
      `limit`, each from the first day to the last, at the heights of 30 and 70 between the panel's two `level` texts; the
      drawing of a pairs idea has none. For a test run with `rsi_sell` 95, which the RSI of `S01` never reaches, the upper `level`
      text reads `95.0000`. Red today: no drawing has a `limit`.
      Test: `LevelsTest.test_the_limits_in_the_small_drawing`
      Plan: N01 "the RSI with its two limits"
      Evidence: `LevelsTest.test_the_limits_in_the_small_drawing` (#225), seen red first on `main`'s code (`AssertionError: [] is not true : no drawing has a limit`).
      broken: C15.4 the levels left out of the panel's high and low → AssertionError: '87.1628' != '95.0000'
      broken: C15.4 the limits drawn at the file's settings → AssertionError: 69.99954191 != 95 within 0.01 delta (25.000458089999995 difference)
      broken: C15.4 a limit that stops a day short of the last → AssertionError: 2867.0 != 2868
      broken: C15.4 the limits drawn over the RSI → AssertionError: 1 not less than 0
- [x] C15.5 **new** — `load` gives `strategies/bbrsi.py`'s `panel` as `["rsi"]` and its `levels` as
      `["rsi_buy", "rsi_sell"]`. Red today: its `panel` is `[]`.
      Test: `BbrsiPanelTest.test_bbrsi_names_its_panel`
      Replaces: C13.1 — was: `load` gives `panel` as `[]` for `strategies/bbrsi.py`; the rest of it is held by C15.10
      Plan: N01 "the RSI with its two limits"
      Evidence: `BbrsiPanelTest.test_bbrsi_names_its_panel` (#227), seen red first on `main`'s code (`AssertionError: Lists differ: [] != ['rsi']`).
      broken: C15.5 BBRSI's levels in the wrong order → AssertionError: Lists differ: ['rsi_sell', 'rsi_buy'] != ['rsi_buy', 'rsi_sell']
- [x] C15.6 **new** — Through `serve --prices`, BBRSI's drawing has the `viewBox` `0 0 640 480`, a title,
      no `<script`, `http://` exactly once, and the six legend texts `price`, `lower`, `upper`, `entry`,
      `exit`, `rsi`, in that order; no text of it lies outside x 0 to 640. Red today: the `viewBox` is
      `0 0 640 320`.
      Test: `BbrsiPanelTest.test_the_small_drawing_of_bbrsi`
      Replaces: C09.9 — was: BBRSI's drawing has five legend texts, with no `rsi`; the rest of it is held by C15.10
      Replaces: C09.11 — was: a drawing linked from an idea's page has the `viewBox` `0 0 640 320`, BBRSI's included
      Replaces: C13.9 — was: a dip idea's drawing is Day 9's
      Replaces: C13.11 — was: BBRSI's drawing has no panel and the `viewBox` `0 0 640 320`; the rest of it is held by C15.10
      Plan: N01 "the RSI with its two limits"; P12 "stay on this computer"
      Evidence: `BbrsiPanelTest.test_the_small_drawing_of_bbrsi` (#227), seen red first on `main`'s code (`AssertionError: '0 0 640 320' != '0 0 640 480'`).
      broken: C15.6 the panel's names left out of the legend → AssertionError: Lists differ: ['price', 'lower', 'upper', 'entry', 'exit'] != ['price', 'lower', 'upper', 'entry', 'exit', 'rsi']
- [x] C15.7 **new** — In a headless browser as C14.12 starts it, the final test's page for `S01` of an idea on
      the copy of BBRSI has two parts; `drawn` gives `names` as `price`, `lower`, `upper` for the first and
      `rsi` for the second, and `levels` as `rsi_buy` 30 and `rsi_sell` 70. The page of an idea on a copy with no
      `PANEL` has one part, one list in `names` and `levels` `[]`; the pairs idea's has its panel's four names in the second list
      and `levels` `[]`. Red today: `drawn` has no `names`.
      Test: `RsiBrowserTest.test_the_names_and_the_levels`
      Plan: N01 "the RSI with its two limits"
      Evidence: `RsiBrowserTest.test_the_names_and_the_levels` (#226), seen red first on `main`'s code (`AssertionError: False is not true : drawn has no names`) on Chrome for Testing's headless shell (H15.3); it skips on the closing machine, which has no browser, and passes in CI's "Tests", where a missing browser fails it.
      broken: C15.7 a name that is not its line's → AssertionError: Lists differ: [['price ', 'lower ', 'upper '], ['rsi ']] != [['price', 'lower', 'upper'], ['rsi']]
      broken: C15.7 the panel's names left out → AssertionError: Lists differ: [['price', 'lower', 'upper']] != [['price', 'lower', 'upper'], ['rsi']]
      broken: C15.7 a level drawn one above its setting → AssertionError: Lists differ: [{'title': 'rsi_buy', 'price': 31}, {'title': 'rsi_sell', 'price': 71}] != [{'title': 'rsi_buy', 'price': 30}, {'title': 'rsi_sell', 'price': 70}]
      broken: C15.7 the levels read from the data, not the library → AssertionError: Lists differ: [] != [{'title': 'rsi_buy', 'price': 30}, {'title': 'rsi_sell', 'price': 70}]
- [x] C15.8 **hold** — BBRSI decides what it decided on Day 2: `tests/test_strategy.py` and
      `tests/test_bbrsi.py` pass unedited by the Day. To break: in `strategies/bbrsi.py`, sell on `rsi` above `rsi_buy`;
      `BbrsiTest.test_decisions_same_as_the_reference` fails.
      Plan: P26 "the RSI (14 days) is under 30"
      Evidence: `tests/test_strategy.py` and `tests/test_bbrsi.py` are unedited between the spec's merge (#221) and `main` at 500f189 (`git diff --stat a1795c2 main` prints nothing for them), and pass at the close.
      broken: C15.8 BBRSI sells on an RSI above its buy limit → AssertionError: False is not true : random: 49438 sell cells differ from the reference
- [x] C15.9 **hold** — The days under the big chart stay inside its box on BBRSI's own page, on a page with one
      part and on a pairs idea's. To break: in `app/chart_page.py`, give the chart's table the page's margin again;
      `ChartDatesTest.test_the_days_are_not_cut_off`, which reads BBRSI's page first, fails on it by name.
      Test: `ChartDatesTest.test_the_days_are_not_cut_off`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
      Evidence: `ChartDatesTest.test_the_days_are_not_cut_off`, edited by #227 to read BBRSI's page first, a page of a copy with no `PANEL` and the pairs page; passes in CI's "Tests".
      broken: C15.9 the page's table margin left on the chart → AssertionError: False is not true : BBRSI: the chart is cut off below
- [x] C15.10 **hold** — A strategy with no `PANEL` is drawn as before: `load` gives `panel` as `[]` for
      `strategies/macd.py` and `tests/strategies/listed.py`, and four names for `strategies/pairs.py`; a `PANEL` that is no
      list of names is refused; the drawing of a copy of BBRSI with no `PANEL` has no element classed `panel`, the
      `viewBox` `0 0 640 320` and the legend texts `price`, `lower`, `upper`, `entry`, `exit`; one with no `CHART`
      has three legend texts. To break: in `app/figure.py`, draw the panel whatever the strategy's `panel`;
      `PanelTest.test_no_panel_without_the_name` fails.
      Test: `PanelFileTest.test_the_panel_of_a_file`, `PanelFileTest.test_a_panel_that_is_no_list`,
      `PanelTest.test_no_panel_without_the_name` and `FigureTest.test_the_legend`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
      Evidence: `PanelFileTest.test_the_panel_of_a_file`, `PanelFileTest.test_a_panel_that_is_no_list`, `PanelTest.test_no_panel_without_the_name` and `FigureTest.test_the_legend`, the first, third and fourth edited by #227 only where they took BBRSI for a strategy with no panel (the first no longer lists it, the other two draw a copy of it with no `PANEL`); pass at the close.
      broken: C15.10 the panel drawn whatever the strategy's PANEL → AssertionError: Lists differ: ['panel'] != []
- [x] C15.11 **new** — BBRSI's own page for `S01` has two parts in the browser, the RSI in the second. Everything else
      C14.12 asks, of it, of the pairs idea's page, of `#trade-2` and of the page with a wrong address, holds. Red today:
      BBRSI's page has one part.
      Test: `BrowserTest.test_the_library_draws_the_data`
      Replaces: C14.12 — was: BBRSI's page has one pane
      Plan: N01 "the RSI with its two limits"

      Evidence: `BrowserTest.test_the_library_draws_the_data` (#227), seen red first on `main`'s code after its edit (`AssertionError: 1 != 2 : BBRSI: the panes are not as drawn`, D15.28); passes in CI's "Tests".
      broken: C15.11 the second part named with the price's lines → AssertionError: False is not true : BBRSI: the RSI is not in the second part
## Verify
```bash
python -m unittest tests.test_rsi_panel tests.test_rsi_browser tests.test_browser tests.test_chart_dates tests.test_steady_chart
python -m unittest tests.test_strategy tests.test_bbrsi tests.test_panel tests.test_figure tests.test_reading tests.test_points tests.test_chart_data tests.test_chart_page
```

## Notes
- **Where it comes from.** H14.6: at their look at Day 14's charts, on 2 Jan 2027, the maintainer
  asked why BBRSI's chart has no RSI, and took the price for the RSI on a chart with both.
- **The fingerprint.** Naming `PANEL` changes `strategies/bbrsi.py`, so an idea locked on the old text
  is refused at its final test. No real idea has been locked on it (`plan.md`: BBRSI still has its final
  test ahead). Demo homes locked on it can still be looked at.
- **Tried before it was written,** in a copy outside the repository, on 2 Jan 2027: the two lines of
  `strategies/bbrsi.py`, the price lines and the text watermark draw as said in Edge, under the page's policy.
  With `PANEL` alone, 8 earlier tests fail: the first seven named under "Tracks" and
  `DipDrawingTest.test_a_dip_drawing_without_another_share`, which "One file for a dip idea" settles.
- **The day to read.** A trade happens at the close of the day after its signal, so the RSI that
  decided it is the day before the arrow's.
- **Hand-off** H15.1 → the maintainer, before the close: open a BBRSI chart and a pairs chart and say
  whether the two parts can be told apart.
- **Hand-off** H15.2 → the maintainer: the driver stops before this Day, as it starts Phase 7 after Phase 5, and
  again after it, as Day 16 has no spec yet.
- **Hand-off** H15.3 → the maintainer: this Linux machine has no browser, so its browser tests skip here, and a skipped test cannot be seen red or broken. Track C ran them on Chrome for Testing's headless shell, with its libraries unpacked from Debian's packages into `/tmp`, outside the repository; a line in CLAUDE.md on how a session gets a browser would save the next one the search.
- **Hand-off** H15.4 → Track D: `draw` in `app/draw.js` is 59 lines after Track C, one under the limit of 60 that no gate measures in JavaScript; a line added to it needs a helper instead.
- **Defect** D15.1 — found: auditor · at: audit · cause: spec · made: Day 15 · catchable: auditor · C13.11 becomes false with BBRSI's panel and no criterion replaced it; fixed before the spec's PR.
- **Defect** D15.2 — found: auditor · at: audit · cause: spec · made: Day 15 · catchable: auditor · the halves of C13.1 and C09.9 that stay true were retired with nothing in force holding them; fixed before the spec's PR.
- **Defect** D15.3 — found: auditor · at: audit · cause: spec · made: Day 15 · catchable: auditor · no browser test drew a chart of one part any more, and C15.9's break bit on the pairs page only; fixed before the spec's PR.
- **Defect** D15.4 — found: auditor · at: audit · cause: spec · made: Day 15 · catchable: auditor · C15.4 asked for a test on which the RSI never passes 70, and no share of the invented prices has one; fixed before the spec's PR.
- **Defect** D15.5 — found: auditor · at: audit · cause: spec · made: Day 15 · catchable: auditor · `LEVELS` with no `PANEL`, or naming a setting that is no number, had no stated answer; fixed before the spec's PR.
- **Defect** D15.6 — found: auditor · at: audit · cause: spec · made: Day 15 · catchable: auditor · four recorded breaks the Day changes were not named; fixed before the spec's PR.
- **Defect** D15.7 — found: auditor · at: audit · cause: spec · made: Day 15 · catchable: auditor · `levels` of a page without them was said two ways; fixed before the spec's PR.
- **Defect** D15.8 — found: auditor · at: audit · cause: spec · made: Day 15 · catchable: auditor · Track C held the browser, seven test edits and the breaks, likely over 400 lines; it is two tracks now; fixed before the spec's PR.
- **Defect** D15.9 — found: auditor · at: audit · cause: spec · made: Day 15 · catchable: auditor · a dip card on the pairs file stops being drawn, which was not said; fixed before the spec's PR.
- **Defect** D15.10 — found: auditor · at: recheck · cause: spec · made: Day 15 · catchable: auditor · a recorded break was to be retired that stays true under C15.10; fixed before the spec's PR.
- **Defect** D15.11 — found: auditor · at: recheck · cause: spec · made: Day 15 · catchable: auditor · the tests' copies of BBRSI were defined from a file the last track changes; fixed before the spec's PR.
- **Defect** D15.12 — found: auditor · at: recheck · cause: spec · made: Day 15 · catchable: auditor · a break was to be re-recorded in one track whose report the next track changes again; fixed before the spec's PR.
- **Defect** D15.13 — found: track-reviewer · at: Track A brief · cause: process · made: Day 15 · catchable: track-reviewer · the brief's five settings that are no number read as Python values put into the file, two of which (`"30"`, `float("inf")`) would not have been refused as no number.
- **Defect** D15.14 — found: track-reviewer · at: Track A brief · cause: process · made: Day 15 · catchable: track-reviewer · the brief named the finds Day 13's two breaks are re-recorded on, but not their replaces, and the recorded replaces no longer compile on the new line.
- **Defect** D15.15 — found: track-reviewer · at: Track A brief · cause: process · made: Day 15 · catchable: track-reviewer · the brief let `ruff format` touch the new test file only, though the style check reads the three app files it changes.
- **Defect** D15.16 — found: review · at: Track A diff · cause: process · made: Day 15 · catchable: track-reviewer · the implementer put C15.3's test in a class of its own, where the spec names `LevelsTest.test_a_dip_idea_needs_one_file`, and let the test's folder go before its server stopped.
- **Defect** D15.17 — found: track-reviewer · at: Track A diff · cause: process · made: Day 15 · catchable: track-reviewer · the five refusals of a setting that is no number failed with one text, so a break of the `True` check reported what a break of the infinite one would.
- **Defect** D15.18 — found: track-reviewer · at: Track A diff · cause: process · made: Day 15 · catchable: track-reviewer · no case reached the half of the first refusal that takes a list holding no text; `LEVELS = [30]` now does.
- **Defect** D15.19 — found: track-reviewer · at: Track A diff · cause: process · made: Day 15 · catchable: track-reviewer · the PR's draft said one seen-red run took all three reds, where its `--expect` matched one; each test was then seen red on its own.
- **Defect** D15.20 — found: track-reviewer · at: Track B diff · cause: process · made: Day 15 · catchable: track-reviewer · C15.4's test was 65 lines, over the limit of 60 for a function; its two scenes moved into helpers.
- **Defect** D15.21 — found: track-reviewer · at: Track B diff · cause: process · made: Day 15 · catchable: track-reviewer · no check read where a limit is drawn in the run with `rsi_sell` 95, so a limit drawn at the file's setting under a text of 95 passed; the upper limit's place is checked first now, and that break has its own report.
- **Defect** D15.22 — found: track-reviewer · at: Track B diff · cause: process · made: Day 15 · catchable: track-reviewer · the PR's draft claimed the limits are drawn under the RSI and keep their width when stretched, and no test read either; both are checked now, the order with a break of its own.
- **Defect** D15.23 — found: review · at: Track B diff · cause: process · made: Day 15 · catchable: none · the breaks were run and recorded before the track-reviewer read the diff, where CLAUDE.md puts the diff review first; they were run again after its fixes.
- **Defect** D15.24 — found: track-reviewer · at: Track C brief · cause: process · made: Day 15 · catchable: track-reviewer · the brief let the watermark's line object be written over several lines, which would have put a second `        color: line.color,` in `app/draw.js` and stopped Day 14's recorded break "every line drawn white" from replaying; it is one line now.
- **Defect** D15.25 — found: track-reviewer · at: Track C brief · cause: process · made: Day 15 · catchable: track-reviewer · the brief put the price lines and their read-back inside `draw`, taking it to about 70 lines, over the limit of 60 for a function that no gate measures in JavaScript; they are a helper of their own.
- **Defect** D15.26 — found: track-reviewer · at: Track C diff · cause: spec · made: Day 15 · catchable: auditor · "The big chart" asks for each name in its line's colour and dashed limits, but C15.7 reads only the names' texts and the limits' titles and values, so a watermark left out, a name in the wrong colour or a solid limit passes; the PR no longer claims them, and the maintainer's look of H15.1 is what sees them.
- **Defect** D15.27 — found: track-reviewer · at: Track D brief · cause: process · made: Day 15 · catchable: track-reviewer · the brief read BBRSI's page first in `ChartDatesTest` and left `chart-dates.json`'s two breaks recorded with their "two panes" report, which that order changes; they are recorded again in Track D.
- **Defect** D15.28 — found: Track D · at: Track D build · cause: process · made: Day 15 · catchable: track-reviewer · the brief asked for `BrowserTest`'s seen red before the edit that makes it red, so the implementer's first run passed on `main` and it stopped; it was run after the edit.
- **Defect** D15.29 — found: self · at: Track D build · cause: process · made: Day 15 · catchable: none · the main session stashed and popped the tree to compare a style count with `main` while the implementer was still editing it; nothing was lost, but an edit made in between would have been.
- **Defect** D15.30 — found: track-reviewer · at: Track D diff · cause: process · made: Day 15 · catchable: track-reviewer · `BrowserTest` gained two assertions the brief did not ask for, one with Track C's message and no page's name and one whose report would print the machine's window size; they are one assertion now, named for BBRSI.
- **Defect** D15.31 — found: driver reviewer · at: Track D PR · cause: process · made: Day 15 · catchable: track-reviewer · Track D recorded `chart-dates.json`'s two breaks again with BBRSI's report but left `specs/changes/chart-dates.md`'s two `broken:` lines with the old "two panes" one, so `break-lines.py --spec` agreed on 0 of 2; the lines are recorded again with the manifest.
- **The maintainer's answer to the question in #228** (H15.1, 2 Jan 2027): yes, the two parts can be told apart on both charts. The charts offered for the look were a BBRSI chart and a pairs chart of invented prices, served from `main` at 024ff9f.
- **The close** (2 Jan 2027): 11 of 11 criteria ticked, each with its test, the PR it landed in and its `broken:` lines, 18 of 18 agreeing with `specs/breaks/day-15.json` (`break-lines.py --spec`). The Verify commands pass on the closing machine, whose four browser tests skip as it has no browser (H15.3); CI's "Tests", where a missing browser fails them, ran them on #227 and #229. H15.4 is settled: Track D added no line to `draw`.
