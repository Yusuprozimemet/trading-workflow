# Day 08 — Charts, and the buttons to approve or stop

**Phase:** 2 · **Depends on:** Day 7 · **Expected PRs:** 5

## Goal
An idea's page draws each share's price with its bands and a mark for every entry and exit of a
test, and has two buttons, approve and stop, that only the page itself can press (H07.1).

## In scope
- `app/chart.py`: the drawing, `chart.svg(prices, strategy, settings, result, share)`,
  which returns the SVG's text from the prices the test's run saw, the loaded strategy, the
  test's settings and the test's record file as a dict (`Result.to_dict()`'s shape); the days
  drawn are always the record's `days`, never the prices' own. It reads no home, so Day 2's eight
  days can be drawn with no record. `app/page.py`: the chart's address and the two buttons;
  `page.server(home, port=PORT, prices=None)`, `prices` a folder's path, read when a drawing is
  asked for and cut there to the days the test's run saw; its defaults keep the two calls as they
  are (`_start` in `tests/test_page.py`, `serve` in `app/__main__.py`).
- `tests/test_chart.py` (`ChartTest`, `ChartPageTest`) and `tests/test_buttons.py` (`ButtonsTest`,
  `StopCommandTest`): `tests/test_page.py` has 717 lines of its 800. `tests/test_no_orders.py`
  allows the SVG namespace (C08.13). `tests/test_chart.py` imports `app.chart` inside each test,
  not at its top, so before Track A each test fails rather than the module not loading.
- `app/ideas.py`: `stop`, and the event `stopped`. No strategy file changes: BBRSI has its `CHART`
  since Day 2, and a file locked for a real idea must stay as it is.

## Out of scope
- Buttons to try, lock or run the final test: those stay commands the maintainer types.
- The chart of a pair's gap — Phase 5. Fake money after a pass — Phase 3.
- Zooming or moving in a chart: it is a drawing, with no script.

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | the charts: C08.1–C08.5, C08.13, C08.14, C08.16 |
| B | | `stop` in `ideas`, the command and the list: C08.7, C08.11 |
| C | | the two buttons: C08.6, C08.8–C08.10, C08.12, C08.15. Starts after B has merged |

## The charts, exactly

`serve` takes `--prices <folder>`. `/idea/<name>` then lists, for each test of the idea (`try-1`,
`try-2` …, `final`), a link for each share, and `/idea/<name>/<test>/<share>.svg` is the drawing:

- the prices are those the test's run saw: for `try-k`, the share's days up to 2024-10-31; for
  `final`, its days up to 2026-12-31. The days drawn, "the test's days", are the days of the record
  file's `days`: every day of a try, and from 2024-11-01 for the final test (`first=FIRST_NEWER`);
- the closes of the test's days as one `<polyline class="price">`;
- each indicator the strategy file names in `CHART` as a `<polyline>` with its name as class: for
  BBRSI, `CHART = ["lower", "upper"]`. It is worked out by the file's own `indicators` with the
  test's settings (the try's `settings`, or the lock's for `final`) on every day the run saw, as
  the run worked it out, then cut to the test's days. A day with no value (NaN, the first 19 of a
  try for a 20-day band) has no point: the line starts at the first day with a value;
- the place of a point: the k-th of the test's days (from 0) is at `x = k`, and a value `v` at
  `y = 400 * (high - v) / (high - low)`, `high` and `low` the highest and lowest of the closes and
  drawn indicator values over the test's days; each written with two decimals, in
  `viewBox="0 0 <days - 1> 400"`;
- for each trade of that share in the test's record file, a `<circle class="entry">` at the day
  and close bought (`bought`, `bought_at`), and a `<circle class="exit">` at the day and close sold
  (`sold`, `sold_at`); each carries `data-day` and `data-close`, the record's own texts.

The drawing is SVG built by Python: no script, and no address but the one every SVG must name,
`xmlns="http://www.w3.org/2000/svg"`, which says what the file is and fetches nothing. Without
`--prices`, an idea's page says `no prices given: no charts`, and a chart's address gets 404.

## The buttons, exactly

- For `POST`, the checks come in this order: the `Host` header (403, Day 7); the method, `POST`
  answered only at `/idea/<name>/approve` and `/idea/<name>/stop` (405 elsewhere, as C07.3); the
  token and the `Origin` header (403); the record (500, as Day 7); the idea in the record (404);
  then the action, whose refusal answers 409. A `ValueError` that is the action's refusal is
  told from a broken record and an unknown idea by these checks running first.
- When `serve` starts it makes a token of 32 random hex digits, kept in memory. Each idea's page
  holds it in the forms of its buttons, as a hidden field.
- A proposed idea's page has the button **Approve**, `<form method="post" action="/idea/<name>/approve" data-button="approve">`;
  every idea that is not stopped has **Stop**, the same with `stop`. A stopped idea's page has no
  form and shows `<p data-field="stopped">stopped on <day></p>`.
- `POST /idea/<name>/approve` and `POST /idea/<name>/stop` do Day 5's `approve` and this Day's
  `stop`, then answer 303 with `Location: /idea/<name>`. They are answered only with a sound `Host` header
  (Day 7), the token in the form, and no `Origin` header other than `http://127.0.0.1:<port>`; else 403,
  and nothing is recorded.
- A refusal of `approve` or `stop` (already approved, already stopped) answers 409 with the
  refusal's line.
- `stop` records `stopped`, a line with no field but those every line has (`number`, `idea`,
  `event`, `day`, `prev`). It refuses only an idea already stopped (`<name> was stopped on
  <day>`), and reads no card: a refused idea can be stopped. A stopped idea keeps everything it
  has, its verdict too; `try_older`, `lock`, `final` and `approve` answer `<name> was stopped on
  <day>`, a check each makes first, before any other refusal and before any write. A stop cannot be undone. Its state, in `ideas` and in the list's `state` cell, is the
  state of its last event before `stopped`, then `, stopped`: a locked idea stopped is
  `locked, stopped`, a passed one `pass, stopped` with `pass` still in its `verdict` cell. The
  count line of Day 7 stays as it is, and `<p data-part="stopped">1 stopped</p>` stands on the
  line after it when n, here 1, is 1 or more.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [ ] C08.1 **new** — For BBRSI's final test on the `dip` set of seed 5000, the drawing of `S01` has
      one `price` line with 565 points; a `lower` line with 565 points, each within 0.01 of the
      place of `indicators`' `lower` worked out on every day from 2016 and cut to the 565 days;
      an `upper` line; and as many `entry` and
      `exit` marks as the record file has trades of `S01`; each mark's `data-day` and `data-close`
      equal that trade's day and close bought, or sold, character for character. Red today: there
      is no `app/chart.py`.
      Test: `ChartTest.test_marks_match_the_trades`
      Plan: P20 "the price with its bands and the entry and exit marks"
- [ ] C08.2 **new** — A mark stands where its trade happened: for the eight days of Day 2 drawn
      for `AAA` (bought 01-03 and 01-09, sold 01-05 and 01-10), the `entry` marks stand at
      `cx` 1.00 and 5.00 and the `exit` marks at 3.00 and 6.00, exactly, each with `cy` within one
      unit of the `price` line's point on that day. Red today:
      there is no `app/chart.py`.
      Test: `ChartTest.test_marks_stand_on_the_line`
      Plan: P20 "the entry and exit marks"
- [ ] C08.3 **new** — The bands drawn are the ones the strategy file gives with the test's own
      settings: for a try with `band_width` 2.5, the `lower` line's points are each within 0.01
      of the places of `indicators`' `lower` with 2.5 (the NaN days left out), and at least one is
      more than 0.01 from the place with 2.0. A strategy file with no `CHART` is drawn
      with the price and the marks only. Red today: there is no `app/chart.py`.
      Test: `ChartTest.test_bands_of_the_tests_settings` and `ChartTest.test_no_chart_list`
      Plan: P20 "charts (the price with its bands"
- [ ] C08.4 **new** — With `--prices`, `/idea/<name>` links one drawing for each share and test, and
      each link answers 200 with the type `image/svg+xml` (the part before `;`); a share or a test
      that is not there, or a share the folder holds no prices of, gets 404. Without `--prices` the page says `no prices given: no charts` and the drawing's address
      gets 404. Red today: `test_links_and_types` starts `page.server(..., prices=<folder>)`, which
      raises `server() got an unexpected keyword argument 'prices'`; `test_without_prices` finds no
      `no prices given: no charts` on the page.
      Test: `ChartPageTest.test_links_and_types` and `ChartPageTest.test_without_prices`
      Plan: P20 "charts"
- [ ] C08.5 **new** — With `--prices`, a drawing linked from an idea's page answers 200 with the
      type `image/svg+xml` (the part before `;`), holds no `<script`, and holds `http://` or `https://` exactly once, in
      `xmlns="http://www.w3.org/2000/svg"`; the same request with another `Host` header gets 403
      (true today, C07.2). Red today: the test starts `page.server(..., prices=<folder>)`, which
      raises `server() got an unexpected keyword argument 'prices'`.
      Test: `ChartPageTest.test_a_drawing_stays_local`
      Plan: P21 "it cannot be opened from another computer"; P12 "stay on this computer"
- [ ] C08.6 **new** — The page of a proposed idea has the Approve button; pressed with the token, it
      answers 303 with `Location: /idea/<name>`, the record gains one `approved` line, and the page
      then holds no `not yet approved` and no `data-button="approve"` form, and still a Stop form.
      Red today: `POST` gets 405.
      Test: `ButtonsTest.test_approve`
      Plan: P20 "buttons to approve or stop"; P18 "approval"
- [ ] C08.7 **new** — `ideas.stop` on a locked idea and on one with the verdict `pass` records
      `stopped`; `try_older`, `lock`, `final` and `approve` then raise `<name> was stopped on <day>`
      and the record's bytes stay the same; `stop` again raises the same. Red today: there is no
      `ideas.stop`.
      Test: `ButtonsTest.test_a_stopped_idea_does_nothing_more`
      Plan: P20 "buttons to approve or stop"
- [ ] C08.8 **new** — A `POST` to either button without the token, with a wrong token, or with the
      token of an earlier start of the server, gets 403, and the record's bytes are the same after
      it. Red today: `POST` gets 405.
      Test: `ButtonsTest.test_no_token_no_press`
      Plan: none — the token stops another site open in the same browser on this computer, decided here (Notes)
- [ ] C08.9 **new** — A `POST` with the right token and the header `Origin: https://example.com`
      gets 403 and the record's bytes stay the same; with `Origin: http://127.0.0.1:<port>`, or
      with no `Origin`, it answers 303. (With the `Host` header `example.com` it gets 403: true
      today, C07.2.) Red today: `POST` gets 405.
      Test: `ButtonsTest.test_another_site_cannot_press`
      Plan: none — the `Origin` check stops another site open in the same browser, decided here (Notes)
- [ ] C08.10 **new** — Approve pressed twice answers 409 the second time with
      `<name> is already approved`, and the record holds one `approved` line; Stop pressed twice
      answers 409 with `<name> was stopped on <day>`. A press for an idea not in the record gets
      404, and one to a broken record 500. Red today: `POST` gets 405.
      Test: `ButtonsTest.test_pressed_twice` and `ButtonsTest.test_no_such_idea`
      Plan: P18 "approval"
- [ ] C08.11 **new** — `python -m app idea stop <name> --home <home>` records the same `stopped`
      line as `ideas.stop` (`event` `stopped`, no other field), and `ideas` gives a locked idea stopped as
      `<name>: locked, stopped, tries: <n>` and `/`'s `state` cell `locked, stopped`. On `/`, the count line is the one
      Day 7 gives for the same ideas, and under it stands `1 stopped`; with no stopped idea there
      is no such line. Red today: `idea` knows no `stop`.
      Test: `StopCommandTest.test_stop_from_the_command`
      Plan: P11 "failures included"
- [ ] C08.12 **hold** — Day 7's `IdeaPageTest.test_every_number_matches_the_record` passes with the
      buttons' forms on the page (its home has no prices, so no chart is drawn: the charts' own
      numbers are C08.1–C08.3's). To break: in `app/page.py`'s `_text`, return `above_holding`
      rounded to a whole number (`str(round(float(value)))`); it reports
      `AssertionError: '793' != '793.12'`.
      Plan: P21 "Every number on it matches the record"
- [ ] C08.13 **hold** — No file under `app/` or `strategies/` names an address other than
      `data.alpaca.markets` and `127.0.0.1`, or holds `/orders` or `paper-api`, except that
      `www.w3.org` is allowed in the one text `xmlns="http://www.w3.org/2000/svg"`: a case inside
      the test gives the search a file holding that text and finds nothing, and one holding
      that text and `http://www.w3.org/1999/xlink` beside it and finds `names www.w3.org`: the
      one exact text is taken out before the search, not the whole file let through. A hold: the
      search lives in the test file, which seen-red copies onto `main`'s code, so the test passes
      there. To break, both ways, in `tests/test_no_orders.py`: take out the step that removes the
      one exact text before the search, a line in `found()`, the search C08.16's test shares,
      quoted in Track A's `broken:` line (the exemption removed), and the search finds
      `names www.w3.org` in the first case; then, that step put back, add `www.w3.org` to the
      allowed names (all of `www.w3.org` allowed), and the second case finds nothing where it
      expects `names www.w3.org`. Track A records both `broken:` lines.
      Test: `NoOrdersTest.test_the_svg_namespace_only`
      Replaces: C03.13 — was: no file under `app/` or `strategies/` names an address other than `data.alpaca.markets` and `127.0.0.1`
      Plan: P10 "No orders, not even practice orders at a broker"; P12 "stay on this computer"
- [ ] C08.15 **new** — Stop, pressed with the token on a locked idea and on one with the verdict
      `pass`, answers 303 and records the same `stopped` line as the command (C08.11); the page
      shows `stopped on <day>` and no form, and the list's `state` cells read `locked, stopped` and
      `pass, stopped`, the second's `verdict` cell still `pass`. Red today: `POST` gets 405.
      Test: `ButtonsTest.test_stop`
      Plan: P20 "buttons to approve or stop"
- [ ] C08.16 **hold** — Day 3's `NoOrdersTest.test_no_order_address` passes with `app/chart.py` and
      its `xmlns`. To break: add `xmlns:xlink="http://www.w3.org/1999/xlink"` beside the `xmlns` in
      `app/chart.py`; the test names `app/chart.py: names www.w3.org`.
      Plan: P10 "No orders, not even practice orders at a broker"
- [ ] C08.14 **new** — Through `serve --prices` on a folder that has every day to 2026-12-31, a
      try's drawing holds no day after 2024-10-31: its `price` line has as many points as the try's
      record has `days`, and no mark's `data-day` is later. Red today: `serve` answers
      `unrecognized arguments: --prices`.
      Test: `ChartPageTest.test_a_try_shows_no_newer_day`
      Plan: P42 "The newer prices open only for a locked idea"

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
- **Assumed:** a browser sends `Origin` with a form `POST` from another site (`Origin: null` from a
  `file://` page, which C08.9's rule refuses), and follows a 303 with a `GET` (RFC 9110, 15.4.4).
  Not run here (no browser in the session). Who checks, before Track C: the maintainer, with Day
  7's `serve` running, opens a local HTML file holding
  `<form method="post" action="http://127.0.0.1:8765/idea/x/stop"><button>go</button></form>`,
  presses it with the browser's network panel open, and reads the request's `Origin` header (the
  answer is Day 7's 405; the header is what counts).
- H07.2 is picked up: its first item by C08.1 and the place of a point (NaN days have none), its
  second by the state `<state>, stopped` (C08.7, C08.11), its third (H04.4) by H08.1.
- **Hand-off** H08.1 → the maintainer: the main stopping point of `plan.md`. Open the page on real
  prices (`serve --home <home> --prices <folder>`), read BBRSI's verdict and one chart, and decide
  whether to go on, and with which phase: 3, 5 or 6. Their Days have no spec yet. At the same stop,
  reword `plan.md`'s "not tried" lines and the dropped hour on ready-made testers (H04.4, H07.2).
- **Hand-off** H08.2 → Phase 3: fake money, day by day, for an idea that passed and is not stopped.
- **Hand-off** H08.3 → the maintainer, with H08.1's choice of phase, for its first Day's audit: H07.3, not taken here, the
  buttons being enough for one Day. A missing or broken card closes the connection with no answer
  on `/` and an idea's page; `%`-escapes in a name are compared undecoded (404); escaping is
  checked on an idea's page only; `Allow: GET` on a 405, the query string cut from the path and
  the default port 8765 are unchecked.
- **Defect** D08.1 — found: auditor · at: audit · cause: spec · made: Day 08 · catchable: auditor ·
  the drawing's `xmlns` names `www.w3.org`, which C03.13's search refuses, and the spec had no
  `Replaces:` line for it (now C08.13).
- **Defect** D08.2 — found: auditor · at: audit · cause: spec · made: Day 08 · catchable: auditor ·
  C08.5's test passed on `main`: a 404 holds no script and no address, and a wrong `Host` already
  gets 403; C08.9's `Host` half and C08.6's `approved` (in `not yet approved`) were true too.
- **Defect** D08.3 — found: auditor · at: audit · cause: spec · made: Day 08 · catchable: auditor ·
  C08.12 claimed the charts on a page whose test gives no prices, and its break was not exact.
- **Defect** D08.4 — found: auditor · at: audit · cause: spec · made: Day 08 · catchable: auditor ·
  hand-offs H07.2 (the 565 `lower` points, NaN days, H04.4) and H07.3 were neither taken, moved
  nor dropped.
- **Defect** D08.5 — found: auditor · at: audit · cause: spec · made: Day 08 · catchable: auditor ·
  unsaid: the days the bands are worked out on, the place of a point, the state cell of a stopped
  idea, the order of a `POST`'s checks, the files of the tests and `chart`'s arguments.
- **Defect** D08.6 — found: auditor · at: audit · cause: spec · made: Day 08 · catchable: auditor ·
  C08.8 and C08.9 named P21 for what the Notes call decided here, C08.10 named P11 for a double
  press; Track B's seven criteria would pass 400 lines (split into B and C); no criterion held a
  try's chart to the older days (P42, now C08.14).
- **Defect** D08.7 — found: auditor · at: recheck · cause: spec · made: Day 08 · catchable: auditor ·
  the first fix gave C08.7 to two tracks and named a test green on `main` under the new C08.13
  (both fail CI's seen-red check), counted C08.2's days from 1 under a rule counting from 0, gave
  `chart.svg` two sources of days, left the order of the stopped refusal unsaid, and named an
  Assumed check that could not run before Track C.
- **Defect** D08.8 — found: auditor · at: recheck · cause: spec · made: Day 08 · catchable: auditor ·
  the second fix gave C08.4, C08.5 and C08.14 a red reason the tests never reach (`server()` and
  `serve` know no `prices` yet), let C08.13 be met in a way C08.16's break would not bite, and
  gave no Track B criterion the list's `locked, stopped` cell.
- **Defect** D08.9 — found: review · at: review · cause: spec · made: Day 08 · catchable: auditor ·
  the spec change brought Day 8 from 12 criteria to 16 but left `specs/README.md`'s table of
  Days at 12.
- **Defect** D08.10 — found: seen red · at: Track A build · cause: spec · made: Day 08 · catchable: auditor ·
  C08.13 was tagged `new` with a red reason, but its search lives in the test file, which
  `seen-red.py` and CI's "Track tests seen red" copy onto `main`'s code: its test passes on `main`
  and cannot be seen red. Retagged `hold`, broken both ways in Track A (#86).
- **Defect** D08.11 — found: auditor · at: recheck · cause: spec · made: Day 08 · catchable: auditor ·
  the retag's first draft placed the exemption's break nowhere (it could have sat in the new test
  alone, and C08.16 would go red with the `xmlns`) and gave D08.10 `found: self` for a seen-red catch.
- **Defect** D08.12 — found: track-reviewer · at: Track A brief · cause: process · made: Day 08 · catchable: track-reviewer ·
  Track A's brief counted 6 chart links where the idea has 4, named a seen-red module (`test_chart`)
  that does not load, gave one `--expect` for four tests' reds, left a new 404 line that would make
  Day 7's break find occur twice, and let a page body, holding an absolute path, into a failure line.
- **Defect** D08.13 — found: track-reviewer · at: Track A brief · cause: spec · made: Day 08 · catchable: auditor ·
  C08.14 is held twice, by the page's cut and by the drawing's record days, and BBRSI's bands look
  only backwards: no one replacement of the cut fails its test. Broken on `serve`'s wiring instead.
- **Defect** D08.14 — found: track-reviewer · at: Track A diff · cause: implementation · made: Day 08 · catchable: track-reviewer ·
  the drawing's 500 line repeated the one Day 7's break "a broken record answered as a page" finds,
  so that break no longer applied, and a missing record or strategy file dropped the connection
  (an uncaught `OSError`); the PR draft also counted the code as 192 changed lines, not 183.
- **Defect** D08.15 — found: break on purpose · at: Track A diff · cause: process · made: Day 08 · catchable: break on purpose ·
  C08.1's first break (the bands worked out on the test's days only) raised an `IndexError`, not an
  assertion: an error proves nothing. Replaced by an exit mark carrying the close bought.
- **Defect** D08.16 — found: review · at: review · cause: spec · made: Day 08 · catchable: auditor ·
  no line or mark of the drawing had a colour, so a browser filled the price and both bands as solid
  black shapes and drew buys and sells as the same black dots. "The charts, exactly" names no colour and
  the tests read only places, so CI and the driver's reviewer passed it; the yusup agent named it in its answer to #97, kept in the
  loop's local log only, and a browser showed it.
- **Defect** D08.17 — found: track-reviewer · at: Track A diff · cause: implementation · made: Day 08 · catchable: track-reviewer ·
  D08.16's first test let an invisible price line (`stroke="none"`) and a line width stretched with the
  drawing pass. Both are now asserted, and the second broken on purpose.
- **Defect** D08.18 — found: track-reviewer · at: Track B brief · cause: process · made: Day 08 · catchable: track-reviewer ·
  Track B's brief left the idea page's "proposed" check on the record's last line, so a proposed
  idea once stopped would have lost its "not yet approved"; the brief also counted the fixture's
  record as 17 lines, not 19 (caught before sending it).
- **Defect** D08.19 — found: review · at: Track B diff · cause: implementation · made: Day 08 · catchable: track-reviewer ·
  the list's stopped line counted states ending in `, stopped`, so a refusal whose reason ends so
  would have been counted; it counts `stopped` lines now. The new test also bound a loop's name
  late in its lambdas and left `check` unsaid on its command (the style check's B023, PLW1510).
- **Defect** D08.20 — found: break on purpose · at: Track B diff · cause: implementation · made: Day 08 · catchable: break on purpose ·
  the test's first look at the list used `assertNotIn`, whose failure prints the page with its
  addresses: `break.py` refused the report. Every look at a page now fails with a fixed message.
- **Defect** D08.21 — found: track-reviewer · at: Track B diff · cause: process · made: Day 08 · catchable: track-reviewer ·
  the track rewrote the text three earlier breaks find (Day 5's "C05.5 the ideas sorted by name",
  Day 7's two on the list's state and a proposed idea's page) and did not record them again; no test
  stops a proposed idea, so its kept "not yet approved" is unchecked (left to Track C, C08.15); and
  the PR's draft misread `brief-check.py`'s last run.
- **Defect** D08.22 — found: track-reviewer · at: Track C brief · cause: process · made: Day 08 · catchable: track-reviewer ·
  Track C's brief let the tests check a press's `Location` with `assertEqual`, whose failure prints a path
  `break.py` refuses, read the stopped line through `_parts(...)[""]`, a `KeyError` on a wrong page, gave no
  source for the token once the record is broken, and gave the token/`Origin` refusal the `Host` refusal's text.
- **Defect** D08.23 — found: track-reviewer · at: Track C diff · cause: implementation · made: Day 08 · catchable: track-reviewer ·
  two presses at once (a double click) could both pass `approve`'s or `stop`'s refusal and write two lines of
  one number, breaking the record; a lock now takes one press at a time, untested. No test held the method
  half of the press's route, the refusal's own text, or the token checked before the record and the idea:
  each is asserted now and broken on purpose.
- **Defect** D08.24 — found: review · at: Track C diff · cause: implementation · made: Day 08 · catchable: track-reviewer ·
  `app/page.py` called a private `buttons._pressed` across modules (now `buttons.pressed`), and C08.15's
  "the page shows `stopped on <day>` and no form" was asserted on the locked idea's page only, not the passed one's.
- **Defect** D08.25 — found: review · at: Track C PR · cause: implementation · made: Day 08 · catchable: track-reviewer ·
  a `PUT` or `DELETE` to a button's address answered Day 7's `only GET is answered` with `Allow: GET`, where
  `POST` is answered, and `app/page.py`'s first line still said "only GET". A button's address now answers
  any other method 405 with `only POST is answered` and `Allow: POST` (a `GET` there too, 404 before).
- **The answer to the question in #86** (an agent's, for this test run): Retag C08.13 hold: its search lives in the test file, so its test passes on main. First open only a spec-change PR, branch day-08/spec-c08-13-hold: replace "Red today" with "To break", both ways (the exemption removed; all of www.w3.org allowed); keep the wording, test and Replaces:; add a Defect line. Then end with PARK: spec change #N is open, ready to merge. Once it is on main, build Track A and record both breaks there. Change no tooling.
