# Day 15 — The RSI under the price

**Phase:** 7 · **Depends on:** Day 14 · **Expected PRs:** 4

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
| C | | BBRSI's two lines of text, and the big chart's levels and names: C15.5–C15.9 |

Tracks A and B change nothing a reader sees: no strategy file names `LEVELS` until Track C. Their
tests use a copy of `strategies/bbrsi.py`, in a temporary folder, with the two lines below added.
New tests live in `tests/test_rsi_panel.py`, the browser's in `tests/test_rsi_browser.py`.

**Earlier tests Track C edits**, each only where it takes BBRSI for a strategy with no panel:
`FigureTest.test_the_legend` and `test_the_server_sends_the_frame`;
`DrawingTest.test_no_text_is_cut_off` and `test_the_two_bands_differ`;
`PanelFileTest.test_the_panel_of_a_file`; `PanelTest.test_no_panel_without_the_name`;
`BrowserTest.test_the_library_draws_the_data`. What the third, fourth and sixth hold stays in
force: the third compares legend texts of one row only, the fourth reads the lines of `plot` only,
and the sixth draws a copy of BBRSI with no `PANEL`. `DipDrawingTest` passes unedited.

**Earlier breaks.** A track that rewrites the find of a recorded break in `specs/breaks/`
re-records it, or retires it with `break.py --retire`, in its own PR.

## The drawing, exactly

**The file.** `strategies/bbrsi.py` gains two lines under its `CHART`:

```python
PANEL = ["rsi"]
LEVELS = ["rsi_buy", "rsi_sell"]
```

`LEVELS` is a list of names of settings. `load` gives it as `levels`, the last field of a `Strategy`,
`[]` by default. It refuses one that is not a list of texts with
`<file>: LEVELS must be a list of names`, and a name that is not in `SETTINGS` with
`<file>: LEVELS names <name>, which is no setting`.

**The data.** For a strategy with `LEVELS`, `points` gives a fourth key, `levels`: for each name in the
file's order, `{"name": <name>, "value": <the test's setting, a number>}`. The settings are the
test's, not the file's: a try with `rsi_buy` 35 has a line at 35. With no `LEVELS` there is no such
key, so C14.3 stands as written.

**One file for a dip idea.** `drawings._read` loads all the card's shares when the card's `kind` is
`pairs`, and the one share otherwise. Until now it asked whether the strategy has a `PANEL`.

**The small drawing.** In the panel each level is a line of class `limit` from the first day to
the last, `darkgray`, dashed, at its value's place. The values the panel is placed between include
the levels, so a line is never outside it. It has no text of its own and no key in the legend.

**The big chart.** Each level is a price line of the library on the panel's first line, with the
setting's name as its title. At the top left of each part stand the names of that part's lines, each in its
line's colour, by the library's text watermark. `drawn` gains two keys: `levels`, the
`title` and `price` the library gives back for each price line, and `names`, for each part the texts handed over.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [ ] C15.1 **new** — `load` gives `levels` as `[]` for `strategies/pairs.py`, `strategies/macd.py` and
      `tests/strategies/listed.py`, and as `["rsi_buy", "rsi_sell"]` for the copy of BBRSI. A file
      whose `LEVELS` is a text, and one whose `LEVELS` is `["rsi_low"]`, are refused with the two
      sentences above. Red today: a `Strategy` has no `levels`.
      Test: `LevelsTest.test_the_levels_of_a_file`
      Plan: P24 "A strategy is one small file"
- [ ] C15.2 **new** — For the copy of BBRSI on `invent(5000, "dip")` and `S01`, `points` gives
      `levels` as 30.0 and 70.0 by their names, and 35.0 and 70.0 for a test run with `rsi_buy` 35;
      for `tests/strategies/listed.py` the data has no key `levels`. Red today: no data has it.
      Test: `LevelsTest.test_the_levels_are_the_tests_settings`
      Plan: N01 "the RSI with its two limits"; P21 "Every number on it matches the record"
- [ ] C15.3 **new** — With only `S01.csv` in the prices folder, the final test's drawing and data of
      `S01`, of a dip idea on the copy of BBRSI, both answer 200 through `serve --prices`. Red today: both answer
      404, as the copy has a `PANEL`.
      Test: `LevelsTest.test_a_dip_idea_needs_one_file`
      Plan: N01 "the RSI with its two limits"
- [ ] C15.4 **new** — The small drawing of C15.2's test has in its `panel` two elements of class
      `limit`, each from the first day to the last, at the heights of 30 and 70 between the panel's two `level` texts; the
      drawing of a pairs idea has none. For a test on which the RSI never passes 70, the upper `level`
      text reads `70.0000`. Red today: no drawing has a `limit`.
      Test: `LevelsTest.test_the_limits_in_the_small_drawing`
      Plan: N01 "the RSI with its two limits"
- [ ] C15.5 **new** — `load` gives `strategies/bbrsi.py`'s `panel` as `["rsi"]` and its `levels` as
      `["rsi_buy", "rsi_sell"]`. Red today: its `panel` is `[]`.
      Test: `BbrsiPanelTest.test_bbrsi_names_its_panel`
      Replaces: C13.1 — was: `load` gives `panel` as `[]` for `strategies/bbrsi.py`; the rest of it, the
      two other files' `[]`, the four names of the pairs file and the refusal, is held here unchanged by its two tests
      Plan: N01 "the RSI with its two limits"
- [ ] C15.6 **new** — Through `serve --prices`, BBRSI's drawing has the `viewBox` `0 0 640 480`, a title,
      no `<script`, `http://` exactly once, and the six legend texts `price`, `lower`, `upper`, `entry`,
      `exit`, `rsi`, in that order; no text of it lies outside x 0 to 640. Red today: the `viewBox` is
      `0 0 640 320`.
      Test: `BbrsiPanelTest.test_the_small_drawing_of_bbrsi`
      Replaces: C09.9 — was: BBRSI's drawing has five legend texts, with no `rsi`; a strategy with no `CHART` has three, which `FigureTest.test_the_legend` still holds
      Replaces: C09.11 — was: a drawing linked from an idea's page has the `viewBox` `0 0 640 320`, BBRSI's included
      Replaces: C13.9 — was: a dip idea's drawing is Day 9's
      Plan: N01 "the RSI with its two limits"; P12 "stay on this computer"
- [ ] C15.7 **new** — In a headless browser as C14.12 starts it, the final test's page of a BBRSI idea and
      `S01` has two parts; `drawn` gives `names` as `price`, `lower`, `upper` for the first and `rsi` for the
      second, and `levels` as `rsi_buy` 30 and `rsi_sell` 70; the pairs idea's page has its
      panel's four names and no `levels`. Everything else C14.12 asks of both pages and of the page with a wrong address
      holds. Red today: BBRSI's page has one part.
      Test: `RsiBrowserTest.test_the_rsi_is_drawn` and `BrowserTest.test_the_library_draws_the_data`
      Replaces: C14.12 — was: BBRSI's page has one pane
      Plan: N01 "the RSI with its two limits"
- [ ] C15.8 **hold** — BBRSI decides what it decided on Day 2: `tests/test_strategy.py` and
      `tests/test_bbrsi.py` pass unedited by the Day. To break: in `strategies/bbrsi.py`, sell on `rsi` above `rsi_buy`;
      `BbrsiTest.test_decisions_same_as_the_reference` fails.
      Plan: P26 "the RSI (14 days) is under 30"
- [ ] C15.9 **hold** — The days under the big chart stay inside its box with BBRSI's second part:
      `tests/test_chart_dates.py` passes unedited. To break: in `app/chart_page.py`, give the chart's table the page's margin again.
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"

## Verify
```bash
python -m unittest tests.test_rsi_panel tests.test_rsi_browser tests.test_browser tests.test_chart_dates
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
  With `PANEL` alone, 8 earlier tests fail: the seven named under "Tracks" and
  `DipDrawingTest.test_a_dip_drawing_without_another_share`, which "One file for a dip idea" settles.
- **The day to read.** A trade happens at the close of the day after its signal, so the RSI that
  decided it is the day before the arrow's.
- **Hand-off** H15.1 → the maintainer, before the close: open a BBRSI chart and a pairs chart and say
  whether the two parts can be told apart.
