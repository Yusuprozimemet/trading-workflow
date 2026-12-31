# Day 14 — An interactive chart

**Phase:** 5 · **Depends on:** Day 13 · **Expected PRs:** 6

## Goal
From an idea's page a reader opens a chart that zooms, drags and shows the day and price under
the pointer, with the bands, the trades' marks and a pair's gap below; it draws the numbers the
app gives it, works with the network off and sends nothing out.

## In scope
- A fixed copy of TradingView's Lightweight Charts 5.4.0 in `vendor/lightweight-charts/`.
- `app/points.py`: the numbers of a drawing as data, in the form the library takes.
- `app/chart_page.py`: a page of its own for one share of one test, `/chart/<idea>/<test>/<share>`,
  its data and the two scripts it loads.
- `app/draw.js`: hands the data to the library; it works out no number.
- Links to these pages from an idea's page, for the idea's last test.

## Out of scope
- Candles and volume: a price file holds the close only, and the tester trades on closes, so a
  high or a low would be a number no verdict used — no Day.
- A script on `/` or on an idea's page: C07.10 stands as written — C14.11 holds it.
- Taking away the drawings of Days 8, 9 and 13: they are the checked version, and they work
  with scripts off.
- BBRSI's RSI or the MACD line under the price: naming `PANEL` in a strategy file changes the
  fingerprint of an idea locked on it — Day 13's Out of scope says the same.
- Drawing tools, live prices, choosing indicators or settings on the chart: a setting changed
  there would be a try nobody counted — no Day.

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | the library's fixed copy: C14.1 |
| B | | the numbers as data: C14.3–C14.5 |
| C | | the addresses, the page and the links, with `app/draw.js` a file of one comment: C14.2, C14.6–C14.11 |
| D | | `app/draw.js` draws, seen in a real browser: C14.12 |

## The chart, exactly

**The library.** `vendor/lightweight-charts/` holds three files, byte for byte as published:
`lightweight-charts.standalone.production.js` from the npm package `lightweight-charts` 5.4.0
(199,981 bytes), the package's `LICENSE` (Apache 2.0), and `NOTICE` from the tag `v5.4.0` of its
repository. `.gitattributes` gains `vendor/** -text`, so no checkout changes a line ending. The
folder stands outside `app/`: C03.13's scan of `app/` refuses the addresses the library names.
Nothing downloads it, neither the app nor a test.

**The addresses.** All are answered under Day 7's rules (the `Host` check first, `GET` only).

| Address | Answer |
|---|---|
| `/script/lightweight-charts.js` | the library's file, `text/javascript` |
| `/script/draw.js` | `app/draw.js`, `text/javascript` |
| `/chart/<idea>/<test>/<share>` | the chart's page, `text/html` |
| `/chart/<idea>/<test>/<share>.json` | its data, `application/json` |

The two scripts are looked up by these two names, never by a path made from the request. An
idea, test or share for which Day 8 gives no drawing has no page and no data either: 404, a
share of the card with no file in the folder of prices included. A card, a record file or a
strategy file that cannot be read answers 500 with the text the drawing's address gives. The page
works out its data before it is sent, so it answers 200 only when its data does.

**Room in `app/page.py`.** It has 393 of the 400 lines a file may hold, and Days 9 to 13 add
calls to it. Track C first moves `_charts` and `_drawing_text` to a new `app/drawings.py`,
unchanged; the routes, the header and the list of links are `app/chart_page.py`'s, and `page.py`
only calls them. `_send` gains one optional argument, the header's text.

**The data.** `points.points(prices, strategy, settings, result, share)` takes what `chart.svg`
takes and gives a dictionary with three keys:

- `lines`: first `price`, then each name of the strategy's `CHART`, in its order. Each is
  `{"name", "precision": 2, "points"}`, with one point for each day of the test:
  `{"time": "2024-01-02", "value": 20.0}`, or `{"time": "2024-01-02"}` alone on a day with no
  value. A value is the number `chart.svg` places, not rounded.
- `panel`: the same for each name of `PANEL`, with `"precision": 4`; `[]` without one.
- `marks`: two for each trade of the share, in the order of their days (the tester never sells
  and buys a share on one day): `{"time", "kind", "close", "position", "shape", "color"}`. `kind` is `entry`
  or `exit`, and `close` the close as the record's file writes it. An order that buys is an
  `arrowUp`, `belowBar`, green (`#2bc4b0`); one that sells is an `arrowDown`, `aboveBar`, red
  (`#ff6b66`). A short sale's entry sells.

A day of the test the prices do not have raises `ValueError`:
`<share>: the folder has no price for <day>`.

The JSON is written with `allow_nan=False`, so a missing value can never leave as `NaN`.

**The page.** It holds, in this order: Day 9's style block; the title Day 9's frame gives; a link
back to the idea and one to the same drawing as SVG; `<div id="chart" data-source="<the data's
address>">`; an empty `<p data-part="reading">`; an empty `<pre data-part="drawn" hidden>`; the
credit; and the two scripts, by `src`. No script is written in the page itself.

It is sent with the header `Content-Security-Policy: default-src 'none'; script-src 'self';
connect-src 'self'; style-src 'unsafe-inline'; img-src 'self' data:`, so the browser itself
refuses a request to any other address.

**The credit.** The licence asks for the text of `NOTICE` and a link to TradingView on the page.
`<p data-part="credit">` holds the text of `NOTICE`, its address made a link with
`rel="noreferrer"`. The address is read from that file: no file of `app/` names it. The library's
own logo is switched off (`attributionLogo: false`), because its link carries the page's
address, the idea's name in it, to TradingView when pressed.

**The script.** `app/draw.js` fetches the data and:

- draws each of `lines` in the first pane and each of `panel` in a second, on a dark ground, the
  line's name as its series' `title`;
- puts `marks` on `price` as arrows with no text: `kind` and `close` are not given to the library;
- shows every day of the test at first: `minBarSpacing` is `0.05` and `fitContent` is called;
- writes in `reading`, as the pointer moves, the day, each line's value to its precision, and for
  each mark of that day its `kind`, `bought at` or `sold at`, and its `close`; with no pointer on
  the chart, the test's last day;
- writes in `drawn`, once the lines are set, one JSON text built from what the library gives
  back (`series.data()`, `series.options().title`, `markers()`, `panes()`), never from the data it fetched:
  `{"panes", "marks", "lines": [{"name", "values", "first", "last"}]}`, `lines` holding the
  panel's too, `values` the count of days with a value, `first` and `last` the first and last
  of them;
- when the data does not come, writes `the chart could not be drawn` in `reading`.

**The links.** With `--prices`, an idea's page holds, after the small charts,
`<ul data-part="open-charts">` with one link to `/chart/<idea>/<test>/<share>` for each share of
the idea's last test, the test Day 9's small charts show. Without `--prices`, or with no test
yet, there is no such list.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [ ] C14.1 **new** — `vendor/lightweight-charts/` holds the three files of "The library" and no
      other; the script's SHA-256 is
      `c46c8cf0ece6dbb2c827220ac3c4f530b839766b3f87ec604c6e4a4587f48cbd`, `NOTICE` names
      TradingView and `LICENSE` is the Apache License 2.0. Red today: there is no `vendor/`.
      Test: `LibraryTest.test_the_fixed_copy`
      Plan: none — `plan.md` names no library for the charts
- [ ] C14.2 **new** — `/script/lightweight-charts.js` and `/script/draw.js` answer 200 with the
      type `text/javascript` and the bytes of their files. Red today: both get 404.
      Test: `ScriptsTest.test_the_two_scripts`
      Plan: P12 "stay on this computer"
- [ ] C14.3 **new** — For the eight days of Day 2 drawn for `AAA`, `points` gives one line,
      `price`, whose eight points run from `2024-01-02` with 20.0 to `2024-01-11` with 20.5 and
      equal the eight closes; `panel` is `[]`; and, with `tests/strategies/listed.py`, there are four marks, `entry`, `exit`,
      `entry`, `exit`, the entries `arrowUp` and green and the exits `arrowDown` and red, each with the day
      and the close of the record's trade. Red today: there is no `app/points.py`.
      Test: `PointsTest.test_the_eight_days`
      Plan: P09 "Every number comes from tested code"
- [ ] C14.4 **new** — For BBRSI's try and its final test on `invent(5000, "dip")` drawn for
      `S01`, the names of `lines` are `price`, `lower`, `upper`; each has one point a day of the
      test, and as many values as the polyline of that class in `chart.svg` has points; each
      value, placed as `chart.svg` places it, is within 0.01 of that point; and the marks' days
      and closes are the `data-day` and `data-close` of its circles. The first 19 days of the try
      have no band: those points of `lower` and `upper` have no `value`, 2,285 of the 2,304 have
      one, and `json.dumps` with `allow_nan=False` accepts the whole. Red today: there is no `app/points.py`.
      Test: `PointsTest.test_the_same_numbers_as_the_drawing` and
      `PointsTest.test_a_day_with_no_value`
      Plan: P21 "Every number on it matches the record"
- [ ] C14.5 **new** — For the hand pair of Day 11 run with `strategies/pairs.py`, `panel` holds
      `gap`, `average`, `upper` and `lower` with the precision 4, `gap` with 8 values and the
      others with 6. For Day 10's hand trade, a short sale, the `entry` is a red `arrowDown` on
      2024-01-03 and the `exit` a green `arrowUp` on 2024-01-08. Red today: there is no
      `app/points.py`.
      Test: `PointsTest.test_the_panel_of_a_pair` and `PointsTest.test_a_short_sale`
      Plan: P56 "The chart of the gap with entry and exit marks"
- [ ] C14.6 **new** — Through `serve --prices`, the data's address of each test and share of an
      idea answers 200 with the type `application/json`; its `price` values equal the closes in
      that share's CSV file on the test's days, and its last day for a try is on or before the
      last older day. Red today: the address gets 404.
      Test: `InteractiveChartTest.test_the_data_is_the_files`
      Plan: P21 "Every number on it matches the record"
- [ ] C14.7 **new** — The chart's page answers 200 with the header of "The page", word for word.
      It holds two `<script` tags, both empty and with the `src` of "The addresses"; its
      `data-source` and its link to the SVG each answer 200; and the only address outside this
      computer in it is TradingView's, in the credit, as text and as one link with
      `rel="noreferrer"`. Red today: the
      address gets 404.
      Test: `InteractiveChartTest.test_the_page_and_its_header` and `InteractiveChartTest.test_the_credit`
      Plan: P12 "stay on this computer"
- [ ] C14.8 **new** — With `--prices`, the page of an idea with a verdict has an `open-charts`
      list with one link a share of its card, each to the `final` test and each answering 200;
      an idea with two tries and no verdict has links to `try-2`. Red today: no page has the
      list.
      Test: `InteractiveChartTest.test_the_links_of_the_last_test`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
- [ ] C14.9 **new** — For an idea whose card is the text `not json`, and for one whose record
      file is gone, the page's address and the data's each answer 500 with the text the
      drawing's address gives; with a folder of prices that lacks the test's last day, each
      answers 500 with `S01: the folder has no price for 2026-12-31`. Red today: all get 404.
      Test: `InteractiveChartTest.test_a_file_that_cannot_be_read`
      Plan: P11 "Every idea is counted"
- [ ] C14.10 **hold** — What is not there stays not there: `/script/page.py`,
      `/script/../app/page.py`, `/script/other.js`, an unknown idea, test or share under
      `/chart/`, a share of the card with no file in the folder, and any chart's address without
      `--prices` get 404; a `POST` to a script or a chart gets 405; another `Host` gets 403; an
      idea's page has no `open-charts` without `--prices`, and no `<script` with it. To break: in
      `app/chart_page.py`, answer `/script/<name>` with the file of that name in `app/`;
      `ChartAbsentTest.test_nothing_else_is_served`, which asks for `/script/page.py` first,
      gets 200.
      Test: `ChartAbsentTest.test_nothing_else_is_served`
      Plan: P21 "it cannot be opened from another computer"
- [ ] C14.11 **hold** — The older pages and drawings are as they were: `tests/test_page.py`,
      `tests/test_chart.py`, `tests/test_buttons.py`, `tests/test_figure.py`,
      `tests/test_panel.py` and `tests/test_no_orders.py` pass, unedited by this Day. To break:
      in `app/page.py`, put the script's tag on an idea's page;
      `IdeaPageTest.test_nothing_from_another_address` fails.
      Plan: P12 "stay on this computer"
- [ ] C14.12 **new** — A headless browser opens the final test's page of the BBRSI idea of
      C14.4, and of a pairs idea; the text it finds in `drawn` has one pane for the first and
      two for the second, and the same count of marks, and for every line the same name, count
      of values, first and last value, as the data's address gives; and it finds no link to TradingView but the credit's. With no browser the test is
      skipped, except where `CI` is set: there it fails. Red at Track D's start: `drawn` is
      empty. Red today: the address gets 404.
      Test: `BrowserTest.test_the_library_draws_the_data`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"

## Verify
```bash
python -m unittest tests.test_vendor tests.test_points tests.test_chart_page tests.test_browser
python -m unittest tests.test_page tests.test_chart tests.test_buttons tests.test_figure tests.test_panel tests.test_no_orders
```

## Notes
- **Provisional.** Written on 31 Dec 2026, before Days 9 to 13 are built. Not read by the
  spec-auditor: it reads this spec at the start of the Day.
- **Why Day 14, in Phase 5.** The maintainer asked on 31 Dec 2026 for a chart like
  TradingView's. Days run in number order and Days 10 to 13 were already written, so it comes
  after them; by then a pair's gap and a short sale's marks exist, and the chart takes both.
- **Decided here, not in `plan.md`:** a library, for the first time; kept as a file in the
  repository, so `requirements.txt` still names `numpy` only. Day 7 decided on pages with no
  script; that holds for every page but this one, which has an address of its own so that no
  earlier criterion is replaced.
- **What the tests do not show.** C14.12 checks what the library was given and holds, not the
  picture, nor the text `the chart could not be drawn`. Zoom, drag, the reading under the pointer, the colours and that every day is in view
  at first are the maintainer's look before the close (H14.2).
- **Arrows with no text.** A mockup drawn with the library on invented prices (31 Dec 2026) had
  `entry 172.18` and the like on every arrow: with 12 trades in 565 days the texts covered one
  another. The reading line gives them instead. The arrow's direction says the same as its
  colour, for a reader who cannot tell red from green.
- The library's file has 7 lines, `LICENSE` about 200: with `NOTICE` that is 210
  of the 400 lines a pull request may change, so Track A holds the copy and its test only.
- A search of the library's file found no `fetch(`, `XMLHttpRequest`, `WebSocket`, `eval(` or
  `new Function`. The page's header is what enforces it.
- Moving to a newer version is a change of its own: new files, a new SHA-256 in C14.1's test.
- The new tests' files: `LibraryTest` and `ScriptsTest` in `tests/test_vendor.py`, `PointsTest`
  in `tests/test_points.py`, `InteractiveChartTest` and `ChartAbsentTest` in `tests/test_chart_page.py`,
  `BrowserTest` in `tests/test_browser.py`.
- **Assumed** — the library draws under the page's header, takes a day with no value as a point
  with a `time` alone, and gives its data back: a trial page with 2,304 invented days, two lines,
  a panel and two marks, opened with `msedge --headless --virtual-time-budget=8000 --dump-dom` →
  `version 5.4.0 panes 2 price 2304 lower 2285 lowervals 2285 markers 2 links 0`, and no
  refusal by the header reported (Edge 159.0.4402.78, Windows 11).
- **Assumed** — `minBarSpacing` must be set for a try to fit: on the same page the default, 0.5,
  showed days 572 to 2303 in 866 pixels after `fitContent`; 0.05 showed days 0 to 2303.
- **Assumed** — what the library works out after the first frame does not always reach a headless
  dump: with `minBarSpacing` 0.05 the visible days were printed in one of three runs. What
  `drawn` holds is set before that frame, and the trial's counts came in every run made with
  `--virtual-time-budget`; the one run with `--timeout=5000` instead printed nothing.
- **Assumed** — CI's `ubuntu-latest` has a Chrome that starts headless | not run: the main
  session, in a pull request's CI, before Track D's brief.
- **Hand-off** H14.1 → Day 14's spec-auditor: what reading did not settle. Whether a test of Days
  7 to 9 counts the links of an idea's page in a way `open-charts` changes; whether the 404s of
  C14.10 are all true before Track C; `figure.framed`, `PANEL` and the text for a broken card as
  Days 9 and 13 built them, which this spec knows only from their specs; and whether
  `points` and `chart.svg` can share the reading of the test's days, lines and trades, so that
  the rule for a short sale stands once.
  Also: how the browser is started beside one already open (a `--user-data-dir` of its own) and
  its time limit, both before Track D's brief; and that C14.2 compares bytes, where `_send`
  takes text and a checkout may be CRLF.
- **Hand-off** H14.2 → the maintainer, before the close: open one dip idea's chart and one pairs
  idea's on invented prices; zoom, drag, move the pointer, and check two marks against the
  trades listed on the idea's page. Then block the data's address in the browser's developer
  tools, reload, and see `the chart could not be drawn`.
- **Hand-off** H14.3 → the maintainer: this is Phase 5's last Day now, so the plan-auditor on
  Phase 5 and the outside review come after its close (H13.2). The real pairs and trend ideas
  need not wait for it: it changes no strategy file and nothing the tester does.
- **Hand-off** H14.4 → Day 9's spec-auditor: a drawing's address gives no answer at all when the
  folder of prices lacks a day of the record (`chart.svg` raises `KeyError`, which `_drawing` does
  not catch). C14.9 settles it for the chart's page only.
- **Defect** D14.1 — found: self · at: spec-change PR · cause: spec · made: Day 14 · catchable:
  spec-change PR · a text on every arrow, as first drafted, covered its neighbours in a mockup
  drawn with the library; the reading line gives the trade now, and the colours are named.
- **Defect** D14.2 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 14 ·
  catchable: spec-change PR · no track owned `app/draw.js`: with it working in Track C, C14.12
  would have been green at Track D's start. Track C has a file of one comment and Track D draws.
- **Defect** D14.3 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 14 ·
  catchable: spec-change PR · nothing said where the new routes go, with `app/page.py` at 393 of
  400 lines.
- **Defect** D14.4 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 14 ·
  catchable: spec-change PR · C14.11 was said to hold "no script on an idea's page", and its test
  starts the server without `--prices`, where the new links never show. C14.10 asks with
  `--prices`.
- **Defect** D14.5 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 14 ·
  catchable: spec-change PR · Track A was said to stay under 400 lines with the scripts' addresses
  in it, when the fixed files alone are 210.
- **Defect** D14.6 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 14 ·
  catchable: spec-change PR · `ChartPageTest` is already a class of `tests/test_chart.py`.
- **Defect** D14.7 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 14 ·
  catchable: spec-change PR · the text for data that does not come had no criterion and was not
  named as unchecked.
- **Defect** D14.8 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 14 ·
  catchable: spec-change PR · three cases were unsaid: a share with no file, a folder that lacks a
  day, a strategy file that cannot be loaded.
- **Defect** D14.9 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 14 ·
  catchable: spec-change PR · "an exit before an entry on the same day" cannot happen in the
  tester, so nothing could fail on it.
- **Defect** D14.10 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 14 ·
  catchable: spec-change PR · `drawn` was to hold names that the three calls it was built from do
  not give.
- **Defect** D14.11 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 14 ·
  catchable: spec-change PR · C14.10's break could have ended in a dropped connection, not a failed
  assertion.
- **Defect** D14.12 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 14 ·
  catchable: spec-change PR · C14.4 spoke of special settings for days with no band; the default
  ones have 19.
