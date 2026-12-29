# Day 08 — Charts, and the buttons to approve or stop

**Phase:** 2 · **Depends on:** Day 7 · **Expected PRs:** 4

## Goal
An idea's page draws each share's price with its bands and a mark for every entry and exit of a
test, and has two buttons, approve and stop, that only the page itself can press (H07.1).

## In scope
- `app/chart.py`: the drawing. `app/page.py`: the chart's address and the two buttons.
- `app/ideas.py`: `stop`, and the event `stopped`. No strategy file changes: BBRSI has its `CHART`
  since Day 2, and a file locked for a real idea must stay as it is.

## Out of scope
- Buttons to try, lock or run the final test: those stay commands the maintainer types.
- The chart of a pair's gap — Phase 5. Fake money after a pass — Phase 3.
- Zooming or moving in a chart: it is a drawing, with no script.

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | the charts: C08.1–C08.5 |
| B | | the two buttons: C08.6–C08.12 |

## The charts, exactly

`serve` takes `--prices <folder>`. `/idea/<name>` then lists, for each test of the idea (`try-1`,
`try-2` …, `final`), a link for each share, and `/idea/<name>/<test>/<share>.svg` is the drawing:

- the closes of that test's days as one line, `class="price"`;
- each indicator the strategy file names in `CHART` as a line with its name as class: for BBRSI,
  `CHART = ["lower", "upper"]`, worked out by the file's own `indicators` with the test's settings;
- for each trade of that share in the test's record file, a mark `class="entry"` at the day and
  close bought, and a mark `class="exit"` at the day and close sold; each mark carries
  `data-day` and `data-close`, the record's own texts.

The drawing is SVG built by Python: no script, and no address but the one every SVG must name,
`xmlns="http://www.w3.org/2000/svg"`, which says what the file is and fetches nothing. Without
`--prices`, an idea's page says `no prices given: no charts`, and a chart's address gets 404.

## The buttons, exactly

- When `serve` starts it makes a token of 32 random hex digits, kept in memory. Each idea's page
  holds it in the forms of its buttons, as a hidden field.
- A proposed idea's page has the button **Approve**; every idea that is not stopped has **Stop**.
- `POST /idea/<name>/approve` and `POST /idea/<name>/stop` do Day 5's `approve` and this Day's
  `stop`, then answer 303 to the idea's page. They are answered only with a sound `Host` header
  (Day 7), the token in the form, and no `Origin` header other than `http://127.0.0.1:<port>`; else 403,
  and nothing is recorded.
- A refusal of `approve` or `stop` (already approved, already stopped) answers 409 with the
  refusal's line.
- `stop` records `stopped`. A stopped idea keeps everything it has, its verdict too, and is shown
  as `stopped`; `try_older`, `lock`, `final` and `approve` answer `<name> was stopped on <day>`.
  A stop cannot be undone. The list shows `stopped` beside the state or verdict the idea had; the
  count line of Day 7 stays as it is, and a line `1 stopped` stands under it when there is one.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [ ] C08.1 **new** — For BBRSI's final test on the `dip` set of seed 5000, the drawing of `S01` has
      one `price` line with 565 points, a `lower` and an `upper` line, and as many `entry` and
      `exit` marks as the record file has trades of `S01`; each mark's `data-day` and `data-close`
      equal that trade's day and close bought, or sold, character for character. Red today: there
      is no `app/chart.py`.
      Test: `ChartTest.test_marks_match_the_trades`
      Plan: P20 "the price with its bands and the entry and exit marks"
- [ ] C08.2 **new** — A mark stands where its trade happened: for the eight days of Day 2 drawn
      for `AAA`, the `entry` marks are above days 2 and 6 of the line and the `exit` marks above
      days 4 and 7, each at the height of its close, within one unit of the drawing. Red today:
      there is no `app/chart.py`.
      Test: `ChartTest.test_marks_stand_on_the_line`
      Plan: P20 "the entry and exit marks"
- [ ] C08.3 **new** — The bands drawn are the ones the strategy file gives with the test's own
      settings: for a try with `band_width` 2.5, the `lower` line's points equal `indicators`'
      `lower` with 2.5, and differ from those with 2.0. A strategy file with no `CHART` is drawn
      with the price and the marks only. Red today: there is no `app/chart.py`.
      Test: `ChartTest.test_bands_of_the_tests_settings` and `ChartTest.test_no_chart_list`
      Plan: P20 "charts (the price with its bands"
- [ ] C08.4 **new** — With `--prices`, `/idea/<name>` links one drawing for each share and test, and
      each link answers 200 with the type `image/svg+xml`; a share or a test that is not there gets
      404. Without `--prices` the page says `no prices given: no charts` and the drawing's address
      gets 404. Red today: the page has no chart.
      Test: `ChartPageTest.test_links_and_types` and `ChartPageTest.test_without_prices`
      Plan: P20 "charts"
- [ ] C08.5 **new** — A drawing holds no `<script`, and no `http://` or `https://` but its one
      `xmlns="http://www.w3.org/2000/svg"`; a request for one with another `Host` header gets 403.
      Red today: the page has no chart.
      Test: `ChartPageTest.test_a_drawing_stays_local`
      Plan: P21 "it cannot be opened from another computer"
- [ ] C08.6 **new** — The page of a proposed idea has the Approve button; pressed with the token, it
      answers 303 to the idea's page, the record gains one `approved` line, and the page then shows
      `approved` and no Approve button. Red today: `POST` gets 405.
      Test: `ButtonsTest.test_approve`
      Plan: P20 "buttons to approve or stop"; P18 "approval"
- [ ] C08.7 **new** — Stop, pressed with the token, records `stopped`; the page and the list show
      the idea as `stopped`, with its verdict still there when it had one; `try_older`, `lock`,
      `final` and `approve` then answer `<name> was stopped on <day>` and record nothing. Red
      today: there is no `stop`.
      Test: `ButtonsTest.test_stop` and `ButtonsTest.test_a_stopped_idea_does_nothing_more`
      Plan: P20 "buttons to approve or stop"
- [ ] C08.8 **new** — A `POST` to either button without the token, with a wrong token, or with the
      token of an earlier start of the server, gets 403, and the record's bytes are the same after
      it. Red today: `POST` gets 405.
      Test: `ButtonsTest.test_no_token_no_press`
      Plan: P21 "it cannot be opened from another computer"
- [ ] C08.9 **new** — A `POST` with the right token and the header `Origin: https://example.com`,
      or with the `Host` header `example.com`, gets 403 and records nothing; with
      `Origin: http://127.0.0.1:<port>` it is answered. Red today: `POST` gets 405.
      Test: `ButtonsTest.test_another_site_cannot_press`
      Plan: P21 "it cannot be opened from another computer"
- [ ] C08.10 **new** — Approve pressed twice answers 409 the second time with
      `<name> is already approved`, and the record holds one `approved` line; Stop pressed twice
      answers 409 with `<name> was stopped on <day>`. A press for an idea not in the record gets
      404. Red today: `POST` gets 405.
      Test: `ButtonsTest.test_pressed_twice` and `ButtonsTest.test_no_such_idea`
      Plan: P11 "Every idea is counted"
- [ ] C08.11 **new** — `python -m app idea stop <name> --home <home>` records the same `stopped`
      line as the button, and `ideas` gives the idea as `stopped`. On `/`, the count line is the one
      Day 7 gives for the same ideas, and under it stands `1 stopped`; with no stopped idea there
      is no such line. Red today: `idea` knows no `stop`.
      Test: `StopCommandTest.test_stop_from_the_command`
      Plan: P11 "failures included"
- [ ] C08.12 **hold** — Day 7's `IdeaPageTest.test_every_number_matches_the_record` passes with the
      charts and the buttons on the page. To break: show the verdict's profit rounded to a whole
      number.
      Plan: P21 "Every number on it matches the record"

## Verify
```bash
python -m unittest discover -s tests
python -m app planted dip
```

## Notes
- **Decided here, not by `plan.md`:** what Stop means (the idea does nothing more and keeps its
  record; it cannot be undone); that only approving and stopping are buttons; the token and the
  `Origin` check, which stop another site open in the same browser from pressing a button.
- C08.7 replaces nothing: Day 5's refusals stay, and `stopped` is one more.
- Day 7's C07.3 says `POST` gets 405 on `/` and on `/idea/<name>`: that stays true, the two buttons
  have addresses of their own.
- **Known limit:** the charts are checked by their points and marks, not by eye. Before Phase 2 is
  called done, the maintainer looks at one chart and says whether it reads well (H08.1).
- **Hand-off** H08.1 → the maintainer: the main stopping point of `plan.md`. Open the page on real
  prices (`serve --home <home> --prices <folder>`), read BBRSI's verdict and one chart, and decide
  whether to go on, and with which phase: 3, 5 or 6. Their Days have no spec yet.
- **Hand-off** H08.2 → Phase 3: fake money, day by day, for an idea that passed and is not stopped.
