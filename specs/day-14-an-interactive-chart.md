# Day 14 — An interactive chart

**Phase:** 5 · **Depends on:** Day 13 · **Expected PRs:** 7

## Goal
From an idea's page a reader clicks a chart and it opens over the whole window, where it zooms and
drags, shows the day and price under the pointer, and gives each mark a number that leads to its
trade's days and prices, so that they can check the record by eye. The bands are on it, and a
pair's gap below. It draws the numbers the app gives it, works with the network off and sends
nothing out.

## In scope
- A fixed copy of TradingView's Lightweight Charts 5.4.0 in `vendor/lightweight-charts/`.
- `app/points.py`: the numbers of a drawing as data, in the form the library takes.
- `app/chart_page.py`: a page of its own for one share of one test, `/chart/<idea>/<test>/<share>`,
  its data and the two scripts it loads.
- `app/draw.js`: hands the data to the library; it works out no number.
- On that page, the list of the share's trades, each leading to its place on the chart.
- On an idea's page, each small chart and each line of the list of all charts opens its chart.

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
| C | | the scripts and the data through the server, with `app/draw.js` a file of one comment: C14.2, C14.6, C14.9, C14.10 |
| D | | the chart's page, its list of trades, and the links to it: C14.7, C14.8, C14.11, C14.13, C14.14 |
| E | | `app/draw.js` draws, seen in a real browser: C14.12 |

**Recorded breaks the tracks may move.** A track that rewrites one of these texts records its break
again; left word for word, they still apply.

- Track B, `app/chart.py`: `trade["sold"], trade["sold_at"])` (Day 8), `trade.get("side")` and
  `opened, closed = closed, opened` (Day 13).
- Track C, `app/drawings.py`: `("days", "trades")` (Day 9), `list(card["shares"]) if drawn.panel else [share]`
  (Day 13, two breaks), `if any(s not in loaded for s in shares):` (Day 13); `app/page.py`:
  `if share not in card["shares"]:` (Day 8).
- Track D, `app/drawings.py`: `a link in the grid` (Day 9), whose report changes with C14.8.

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
works out its data before it is sent, so it answers 200 only when its data does. A script's address
reads no record, but it stands behind the same first steps as every address: with a record of ideas
that cannot be read it answers 500, as `/` does.

**Room in `app/page.py`.** It has 387 of the 400 lines a file may hold, so it only calls: the
addresses, the page, its header and its list are `app/chart_page.py`'s, which does not import
`app/page.py` (the two would import each other); what it needs of `_tests` and `_names` is given to
it. `_send` gains one optional argument, the header's text, and sends `bytes` as they are: a script
is read with `read_bytes`, since `app/draw.js` has other line endings in a Windows checkout and
reading it as text would change them.

**Where the numbers come from.** `_drawing_text` in `app/drawings.py` loads the folder, takes all
the card's shares for a strategy with a `PANEL`, cuts the prices to the test's last day and reads
the result. Track C takes that part out into a function that returns the cut prices, the strategy and
the result, or `None`; the drawing and the data both use it, so each rule stands once and the drawing
is unchanged. The 404 and 500 rules of `page.py`'s `_drawing` are shared in the same way.

**The data.** `points.points(prices, strategy, settings, result, share)` takes what `chart.svg`
takes and gives a dictionary with three keys:

- `lines`: first `price`, then each name of the strategy's `CHART`, in its order. Each is
  `{"name", "precision": 2, "color", "points"}`, with one point for each day of the test:
  `{"time": "2024-01-02", "value": 20.0}`, or `{"time": "2024-01-02"}` alone on a day with no
  value. A value is the number `chart.svg` places, not rounded. `color` is the name's in
  `chart.colours(strategy)`, as in the drawing.
- `panel`: the same for each name of `PANEL`, with `"precision": 4`; `[]` without one.
- `marks`: two for each trade of the share, in the order of their days (the tester never sells
  and buys a share on one day): `{"time", "trade", "kind", "close", "position", "shape", "color"}`.
  `trade` is the trade's number, from 1 in the order of their entry days. `kind` is `entry` or `exit`,
  and `close` the close as the record's file writes it. `color` is the kind's in `chart.MARK_COLOURS`,
  as in the drawing: entry `#2bc4b0`, exit `orangered`. The arrow gives the order: one that buys is an
  `arrowUp`, `belowBar`; one that sells an `arrowDown`, `aboveBar`. A short sale's entry sells.

The days, closes and lines are `chart._lines`'s, and which order of a trade is its entry is worked out
in one function of `app/chart.py` that `_marks` uses too, so the rule for a short sale stands once.

A day of the test the prices do not have raises `ValueError`:
`<share>: the folder has no price for <day>`.

The JSON is written with `allow_nan=False`, so a missing value can never leave as `NaN`.

**The page.** It holds, in this order: Day 9's style block, and after it a short one of this page's
own; a `<title>` and an `<h1>`, both `<share> · <test> · <n> trades`, the words of the drawing's title;
a link back to the idea and one to the same drawing as SVG; an empty `<p data-part="reading">`;
`<div id="chart" data-source="<the data's address>">`; the list of trades; an empty
`<pre data-part="drawn" hidden>`; the credit; and the two scripts, by `src`. No script is written in
the page itself.

The page's own style makes the body as wide as the window less 3rem, where Day 9's keeps it to 66rem;
the `<h1>` 1.5rem; and the chart `75vh` high. So the title, the reading and the whole chart stand in
the window at once, and the reading is in sight while the pointer is on the chart.

**The list of trades.** `<table data-part="trades">` has one row for each trade of the share, in the
order of their numbers: the number, as a link to `#trade-<n>`; `long` or `short`; the entry's day and
close; the exit's day and close, as the record's file writes them. No element has the id `trade-<n>`,
so the browser itself scrolls nowhere. With scripts off the list still reads.

The page is sent with the header `Content-Security-Policy: default-src 'none'; script-src 'self';
connect-src 'self'; style-src 'unsafe-inline'; img-src 'self' data:`, so the browser itself
refuses a request to any other address.

**The credit.** The licence asks for the text of `NOTICE` and a link to TradingView on the page.
`<p data-part="credit">` holds the text of `NOTICE`, its address made a link with
`rel="noreferrer"`. The address is read from that file: no file of `app/` names it. The library's
own logo is switched off (`attributionLogo: false`), because its link carries the page's
address, the idea's name in it, to TradingView when pressed.

**The script.** `app/draw.js` fetches the data and:

- makes the chart with `autoSize: true`, so that it fills its element when the window changes;
- draws each of `lines` in the first pane and each of `panel` in a second, on a dark ground, the
  line's name as its series' `title` and its `color` as its colour;
- puts `marks` on `price` as arrows whose only text is the trade's number: `kind` and `close` are not
  given to the library;
- shows every day of the test at first: `minBarSpacing` is `0.05` and `fitContent` is called; and
  keeps `rightOffsetPixels: 70` free at the right, or the lines' names cover the newest marks;
- writes in `reading`, as the pointer moves, the day, each line's value to its precision, and for
  each mark of that day its trade's number, its `kind`, `bought at` or `sold at`, and its `close`;
  with no pointer on the chart, the test's last day. That first text is written before the first
  frame;
- for an address that ends in `#trade-<n>` at the start, and at every click on a number in the list,
  the same one pressed again included, brings `reading` and the chart into the window, shows the days
  from 20 before the trade's entry to 20 after its exit, and writes in `reading`
  `trade <n>: entry <day> <bought or sold> at <close>, exit <day> <bought or sold> at <close>`, until
  the pointer moves over the chart; a number no trade has changes nothing;
- writes in `drawn`, once the lines are set, one JSON text built from what the library gives
  back (`series.data()`, `series.options()`, `markers()`, `panes()`), never from the data it fetched:
  `{"panes", "marks", "size", "window", "lines": [{"name", "color", "values", "first", "last"}]}`, `lines`
  holding the panel's too, `values` the count of days with a value, `first` and `last` the first and
  last of them, `marks` the arrows' texts in their order, `size` the width and height of the
  chart's element, and `window` the window's `innerWidth` and `innerHeight`;
- when the data does not come, writes `the chart could not be drawn` in `reading`.

**The links.** With `--prices`, on an idea's page:

- each `<img>` of `chart-grid` stands in a link to `/chart/<idea>/<test>/<share>`, the chart of the
  same test and share, so a click on a small chart opens it;
- each line of the list in `all-charts` is `<test> <share>`, a link to that chart, followed by a
  second link, `picture`, to the drawing as SVG, as today.

Nothing on the idea's page is a script: these are plain links. Day 9's words "The grid adds no
`href`" end with this Day (C14.8).

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [x] C14.1 **new** — `vendor/lightweight-charts/` holds the three files of "The library" and no
      other; the script's SHA-256 is
      `c46c8cf0ece6dbb2c827220ac3c4f530b839766b3f87ec604c6e4a4587f48cbd`, `NOTICE` names
      TradingView and `LICENSE` is the Apache License 2.0. Red today: there is no `vendor/`.
      Test: `LibraryTest.test_the_fixed_copy`
      Plan: none — `plan.md` names no library for the charts
      Evidence: `LibraryTest.test_the_fixed_copy` (#206), seen red first on `main`'s code (`AssertionError: False is not true : there is no vendor/lightweight-charts/`).
      broken: the library's copy changed by one byte → AssertionError: '917072c717c70856f4bbc331dcd9221bb87023f456768131f8aeec373365e03d' != 'c46c8cf0ece6dbb2c827220ac3c4f530b839766b3f87ec604c6e4a4587f48cbd'
- [x] C14.2 **new** — `/script/lightweight-charts.js` and `/script/draw.js` answer 200 with the
      type `text/javascript` and the bytes of their files, read with `read_bytes`. Red today: both get 404.
      Test: `ScriptsTest.test_the_two_scripts`
      Plan: P12 "stay on this computer"
      Evidence: `ScriptsTest.test_the_two_scripts` (#208), seen red first on `main`'s code with `ChartDataTest` (`AssertionError: 404 != 200 : try-1 S01 answered 404`, the line quoting `ChartDataTest`'s failure only).
      broken: a script sent one byte short → AssertionError: False is not true : lightweight-charts.js is not its file's bytes
- [x] C14.3 **new** — For the eight days of Day 2 drawn for `AAA`, `points` gives one line,
      `price`, whose eight points run from `2024-01-02` with 20.0 to `2024-01-11` with 20.5 and
      equal the eight closes; `panel` is `[]`; and, with `tests/strategies/listed.py`, there are four marks, `entry`, `exit`,
      `entry`, `exit`, of the trades 1, 1, 2, 2, the entries `arrowUp` and `#2bc4b0` and the exits `arrowDown` and
      `orangered`, each with the day and the close of the record's trade. Red today: there is no `app/points.py`.
      Test: `PointsTest.test_the_eight_days`
      Plan: P09 "Every number comes from tested code"
      Evidence: `PointsTest.test_the_eight_days` (#207), seen red first on `main`'s code (`FAILED (errors=5)`: there is no `app.points`, imported inside each test).
      broken: an entry that buys drawn as a sale → AssertionError: 'arrowDown' != 'arrowUp'
- [x] C14.4 **new** — For BBRSI's try and its final test on `invent(5000, "dip")` drawn for
      `S01`, the names of `lines` are `price`, `lower`, `upper`, each with its `stroke` in `chart.svg` as
      `color`; each has one point a day of the test, and as many values as the polyline of that class in `chart.svg` has points; each
      value, placed as `chart.svg` places it, is within 0.01 of that point; and the marks' days
      and closes are the `data-day` and `data-close` of its circles. The first 19 days of the try
      have no band: those points of `lower` and `upper` have no `value`, 2,285 of the 2,304 have
      one, and `json.dumps` with `allow_nan=False` accepts the whole. Red today: there is no `app/points.py`.
      Test: `PointsTest.test_the_same_numbers_as_the_drawing` and
      `PointsTest.test_a_day_with_no_value`
      Plan: P21 "Every number on it matches the record"
      Evidence: `PointsTest.test_the_same_numbers_as_the_drawing` and `PointsTest.test_a_day_with_no_value` (#207), seen red first with C14.3's.
      broken: a value moved off the drawing's point → AssertionError: np.float64(0.4452341897623029) not less than or equal to 0.01 : price: a point is not at its value's height
      broken: a day with no value written as NaN → AssertionError: {'time': '2016-01-04', 'value': nan} != {'time': '2016-01-04'}
- [x] C14.5 **new** — For the hand pair of Day 11 run with `strategies/pairs.py` at
      `{"days": 3, "wide": 1.0}`, `panel` holds `gap`, `average`, `upper` and `lower` with the precision 4
      and four different colours, those of `chart.colours`, `gap` with 8 values and the
      others with 6. For Day 10's hand trade, a short sale, the `entry` is an `arrowDown` of `#2bc4b0` on
      2024-01-03 and the `exit` an `arrowUp` of `orangered` on 2024-01-08. Red today: there is no
      `app/points.py`.
      Test: `PointsTest.test_the_panel_of_a_pair` and `PointsTest.test_a_short_sale`
      Plan: P56 "The chart of the gap with entry and exit marks"
      Evidence: `PointsTest.test_the_panel_of_a_pair` and `PointsTest.test_a_short_sale` (#207), seen red first with C14.3's.
      broken: the panel at the price's precision → AssertionError: 2 != 4 : gap: the precision is not 4
      broken: a short sale's entry drawn as a buy → AssertionError: 'belowBar' != 'aboveBar'
- [x] C14.6 **new** — Through `serve --prices`, the data's address of each test and share of an
      idea answers 200 with the type `application/json`; its `price` values equal the closes in
      that share's CSV file on the test's days, and its last day for a try is on or before the
      last older day. Red today: the address gets 404.
      Test: `ChartDataTest.test_the_data_is_the_files`
      Plan: P21 "Every number on it matches the record"
      Evidence: `ChartDataTest.test_the_data_is_the_files` (#208), seen red first on `main`'s code (`AssertionError: 404 != 200 : try-1 S01 answered 404`).
      broken: the data's prices moved off the file's closes → AssertionError: False is not true : try-1 S01: a price differs from the file's close
- [x] C14.7 **new** — The chart's page answers 200 with the header of "The page", word for word.
      Its `<title>` and its `<h1>` read `S01 · final · <n> trades`, `<n>` the count of the record's trades of
      `S01`. It holds two `<script` tags, both empty and with the `src` of "The addresses"; its
      `data-source` and its link to the SVG each answer 200; and the only address outside this
      computer in it is TradingView's, in the credit, as text and as one link with
      `rel="noreferrer"`. Red today: the
      address gets 404.
      Test: `InteractiveChartTest.test_the_page_and_its_header` and `InteractiveChartTest.test_the_credit`
      Plan: P12 "stay on this computer"
      Evidence: `InteractiveChartTest.test_the_page_and_its_header` and `InteractiveChartTest.test_the_credit` (#209), seen red first on `main`'s code with the other new tests of its file, in #209's one seen-red run.
      broken: the page's header lets images come from anywhere → AssertionError: False is not true : the page's policy is not the spec's
      broken: the credit's link sends the page's address → AssertionError: '<a href="https://www.tradingview.com/" rel="noreferrer">https://www.tradingview.com/</a>' not found in 'TradingView Lightweight Charts™<br>Copyright (с) 2025 TradingView, Inc. <a href="https://www.tradingview.com/" rel="external">https://www.tradingview.com/</a>' : the credit does not link the address
- [x] C14.8 **new** — With `--prices`, the page of an idea with two tries and no verdict holds a
      `chart-grid` with one `<img>` for each share of its card, each `src` an address of `try-2` that
      answers 200 with the type `image/svg+xml`, and each standing in a link to `/chart/` with the same
      idea, test and share, which answers 200; with a verdict, the grid's are the final test's. In
      `<details data-part="all-charts">`, closed at first, each test and share has one link to its
      chart and one, `picture`, to its SVG, and each answers 200. No `src` or `href` leaves
      `127.0.0.1`. Served again without `--prices` the page has no grid and no link to `/chart/`. Red
      today: no image stands in a link.
      Replaces: C09.12 — was: the grid of small charts holds no link, and the closed list links to the SVG drawings only
      Test: `GridTest.test_the_last_test_is_shown` and
      `InteractiveChartTest.test_a_click_opens_the_chart`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
      Evidence: `GridTest.test_the_last_test_is_shown` and `InteractiveChartTest.test_a_click_opens_the_chart` (#209), seen red first on `main`'s code (`AssertionError: False is not true : no image stands in a link to its try-2 chart`). #209 also re-recorded Day 9's grid break (`a link in the grid`, D14.57), listed here because its report is now C14.8's; C09.12's tick is unchanged.
      broken: the list's line links the picture, not the chart → AssertionError: 0 != 1 : no link to try-1 S01
      broken: a grid's image linked to its picture, not its chart → AssertionError: False is not true : no image stands in a link to its try-2 chart
      broken: a link in the grid → AssertionError: False is not true : no image stands in a link to its try-2 chart
- [x] C14.9 **new** — For an idea whose card is the text `not json`, for one whose record file is
      gone and for one whose strategy file cannot be read, the data's address answers 500 with the
      text the drawing's address gives; the test compares the two and prints neither, since a text
      can hold a path of this computer. With a folder of prices that lacks the test's last day, it
      answers 500 with `S01: the folder has no price for 2026-12-31`. Red today: all get 404.
      Test: `ChartDataTest.test_a_file_that_cannot_be_read`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
      Evidence: `ChartDataTest.test_a_file_that_cannot_be_read` (#208), seen red first with C14.6's.
      broken: the data read with another strategy file than the drawing → AssertionError: False is not true : the strategy file cannot be read: the data's text differs from the drawing's
- [x] C14.10 **hold** — What is not there stays not there: `/script/page.py`,
      `/script/../app/page.py`, `/script/other.js`, an unknown idea, test or share under
      `/chart/`, a share of the card with no file in the folder, and any chart's address without
      `--prices` get 404; a `POST` to a script or a chart gets 405; another `Host` gets 403; an
      idea's page has no `<script` with `--prices`. Added green by Track C before its code, and passing
      unedited after Track D's. To break: in
      `app/chart_page.py`, answer `/script/<name>` with the file of that name in `app/`;
      `ChartAbsentTest.test_nothing_else_is_served`, which asks for `/script/page.py` first,
      gets 200.
      Test: `ChartAbsentTest.test_nothing_else_is_served`
      Plan: P21 "it cannot be opened from another computer"
      Evidence: `ChartAbsentTest.test_nothing_else_is_served` (#208), green on `main` before Track C's code; `b3532a7`, after the code, changed its failure messages only (no served text printed), and it passed unedited after Track D's (#209 does not touch `tests/test_chart_data.py`).
      broken: a script looked up as a file of app/ by the request's name → AssertionError: 200 != 404 : request 1 answered 200
- [x] C14.11 **hold** — The older pages and drawings are as they were: `tests/test_page.py`,
      `tests/test_chart.py`, `tests/test_buttons.py`, `tests/test_panel.py`, `tests/test_trades.py`,
      `tests/test_summary.py`, `tests/test_reading.py` and `tests/test_no_orders.py` pass, unedited by
      this Day, and `tests/test_figure.py` with one assertion changed, the one that the grid holds no
      link (C14.8): C13.9's "unedited" was said of Day 13. To break:
      in `app/page.py`, put the script's tag on an idea's page;
      `IdeaPageTest.test_nothing_from_another_address` fails.
      Plan: P12 "stay on this computer"
      Evidence: the eight files unedited since `674c2e6`, before the Day's tracks, and `tests/test_figure.py` with the one assertion of C14.8 (`git diff 674c2e6 HEAD --stat` over the nine files: `tests/test_figure.py | 5 ++++-` only); green in CI on #206 to #210.
      broken: a script on an idea's page → AssertionError: False is not true : calm-dip holds <script
- [x] C14.12 **new** — A headless browser, started with every address but `127.0.0.1` cut off and a
      window of 1600 by 900, opens the final test's page of the BBRSI idea of C14.4, and of a pairs
      idea. The text it finds in `drawn` has one pane for the first and two for the second; its
      `marks` are the numbers of the trades of the data's `marks`, in their order; for every line it
      has the same name, colour, count of values, first and last value as the data's address gives;
      and its `size` is at least the `window`'s width less 64, and 0.74 of its height. `reading` holds the test's last day and each
      line's last value to its precision; opened again at `#trade-2`, it holds the days and closes of
      the second row of the list of trades; and for a page whose data's address is made wrong, exactly
      `the chart could not be drawn`. The page has no link to TradingView but the credit's. With
      no browser the test is skipped, except where `CI` is set: there it fails. Red at Track E's start:
      `drawn` is empty. Red today: the address gets 404.
      Test: `BrowserTest.test_the_library_draws_the_data`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
      Evidence: `BrowserTest.test_the_library_draws_the_data` (#210), seen red at Track E's start (`AssertionError: drawn is empty`); run in CI's shard 1, where `CI` is set, green on #210. Skipped on a machine with no browser.
      broken: an arrow numbered one past its trade → AssertionError: False is not true : BBRSI: the marks are not drawn
      broken: the panel drawn in the price's pane → AssertionError: 1 != 2 : pairs: the panes are not as drawn
      broken: every line drawn white → AssertionError: False is not true : BBRSI: a line is not drawn as its data
      broken: the reading one digit too fine → AssertionError: False is not true : BBRSI: a line is missing from the reading
      broken: a short sale's entry read as bought → AssertionError: False is not true : the trade's reading is not its sentence
      broken: no word when the data does not come → AssertionError: False is not true : no notice for missing data
      broken: the library's own logo left on → AssertionError: True is not false : BBRSI: a link to TradingView outside the credit
      broken: a chart half the window high → AssertionError: False is not true : BBRSI: the chart is too short
- [x] C14.13 **new** — In each case of C14.9 the page's address answers 500 with the text the data's
      address gives; the test prints neither. Red today: all get 404.
      Test: `InteractiveChartTest.test_a_page_that_cannot_be_made`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
      Evidence: `InteractiveChartTest.test_a_page_that_cannot_be_made` (#209), seen red first with C14.7's.
      broken: the page made without its data → AssertionError: 200 != 500 : the strategy file cannot be read: the page answered 200
- [x] C14.14 **new** — The chart's page lists the trades of its share: for the final test of C14.4's
      idea and `S01`, the rows hold the numbers from 1, `long`, and the days and closes of the
      record's trades, in the order of their entry days, and each number's two marks in the data have
      the row's days and closes; each number links to `#trade-<n>`, and no element has that id. For a
      share sold short the row reads `short`, its entry the day it was sold. Red today: the address
      gets 404.
      Test: `InteractiveChartTest.test_the_list_of_trades`
      Plan: P21 "Every number on it matches the record"
      Evidence: `InteractiveChartTest.test_the_list_of_trades` (#209), seen red first with C14.7's.
      broken: a long trade listed as short → AssertionError: 'short' != 'long'

## Verify
```bash
python -m unittest tests.test_vendor tests.test_points tests.test_chart_data tests.test_chart_page tests.test_browser
python -m unittest tests.test_page tests.test_chart tests.test_buttons tests.test_figure tests.test_panel tests.test_no_orders tests.test_trades tests.test_summary tests.test_reading
```

## Notes
- **Read by the spec-auditor on 1 Jan 2027,** started by hand on `de2a3c2` (H09.4): 14 findings, all
  settled in this pull request.
- **The maintainer's word, 1 Jan 2027,** on the page as Day 13 left it: a click on a chart does
  nothing, the picture opens small in a corner, and nobody can tell where a mark stands, so the
  reader cannot check anything. The links (C14.8), the size (C14.12) and the list of trades (C14.14)
  come from it, and so do entry and exit keeping one colour each in both pictures.
- **Why Day 14, in Phase 5.** The maintainer asked on 31 Dec 2026 for a chart like
  TradingView's. Days run in number order and Days 10 to 13 were already written, so it comes
  after them; by then a pair's gap and a short sale's marks exist, and the chart takes both.
- **Decided here, not in `plan.md`:** a library, for the first time; kept as a file in the
  repository, so `requirements.txt` still names `numpy` only. Day 7 decided on pages with no
  script; that holds for every page but this one, which has an address of its own so that no
  earlier criterion is replaced.
- **What the tests do not show.** C14.12 checks what the library was given and holds, not the
  picture. Zoom, drag, the reading under the pointer, a click in the list, and that every day is in view
  at first are the maintainer's look before the close (H14.2).
- **Arrows with a number only.** A mockup drawn with the library on invented prices (31 Dec 2026) had
  `entry 172.18` and the like on every arrow: with 12 trades in 565 days the texts covered one
  another. A number of one or two digits leads to the row that gives the rest. The arrow's direction
  says buy or sell, and its colour entry or exit.
- The library's file has 7 lines, `LICENSE` 201 and `NOTICE` 2: that is 210
  of the 400 lines a pull request may change, so Track A holds the copy and its test only.
- A search of the library's file found no `fetch(`, `XMLHttpRequest`, `WebSocket`, `eval(` or
  `new Function`. The page's header is what enforces it.
- Moving to a newer version is a change of its own: new files, a new SHA-256 in C14.1's test.
- The new tests' files: `LibraryTest` and `ScriptsTest` in `tests/test_vendor.py`, `PointsTest`
  in `tests/test_points.py`, `ChartDataTest` and `ChartAbsentTest` in `tests/test_chart_data.py`,
  `InteractiveChartTest` in `tests/test_chart_page.py`, `BrowserTest` in `tests/test_browser.py`.
  All run in CI's test shard 1, where a test nobody named slow goes. `tests/test_points.py` imports
  `app.points` inside each test: a file that does not load is no red to `track-red.py`.
- **How the browser is found and started (Track E).** `google-chrome`, `chromium` and `msedge` on the
  path, in that order, then Edge's and Chrome's folders under `C:/Program Files (x86)` and
  `C:/Program Files`. Started with `--headless --disable-gpu --no-first-run --window-size=1600,900
  --virtual-time-budget=8000 --dump-dom`, a `--user-data-dir` of the test's own, so that one already
  open does not take the address, and `--host-resolver-rules="MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"`.
  A start has 60 seconds; past them the test fails with a fixed text. The auditor's 13 starts beside an
  open Edge all filled `drawn`; those it timed took 2.3 to 5.0 seconds.
- For Track C's and D's briefs: with everything but the calls in `app/chart_page.py`, and `_drawing`
  given the function that makes the text rather than written twice, the recheck's trial left
  `app/page.py` at 399 of its 400 lines. `NoOrdersTest` refuses `https://` followed by anything in
  `app/`, a pattern included, so the code that links `NOTICE`'s address may not hold it.
- **Known limit:** a name in `CHART` that the strategy file does not give raises a `KeyError`, which
  the drawing's address does not catch today; the chart's addresses do the same (Day 13 accepted it).
- **Tried at the recheck,** in headless Edge 159 on a trial of all five tracks: the colours and the
  numbers come back from the library, `orangered` is taken as a colour, and a pairs final has two panes
  and 24 numbers that can be read. In a try of 39 trades about five pairs of numbers overlap until the
  reader zooms. A window asked for at 1600 by 900 gave the page 1556 by 751, so C14.12 measures against
  `window`, not against a fixed size.
- Track A checks `git ls-files --eol vendor` after its commit: the audit could not try the
  `.gitattributes` line.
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
  session, in a pull request's CI, before Track E's brief.
- **Hand-off** H14.1 → Day 14's spec-auditor: answered on 1 Jan 2027. No test of Days 7 to 9 counts a
  link to `/chart/`; the 404s of C14.10 are true on `de2a3c2` for the ten requests tried, the cases of a
  share with no file and of a chart without `--prices` not among them; what the two pictures share is
  in "The data" and "Where the numbers come from"; the browser and the bytes are above.
- **Hand-off** H14.2 → the maintainer, before the close: open one dip idea's chart and one pairs
  idea's on invented prices, each by a click on its small chart; see that it fills the window; zoom,
  drag, move the pointer, press two trades in the list and check that the chart goes to them. Press
  the last trade of a long list too: the chart and the reading must both be in the window.
- **Hand-off** H14.3 → the maintainer: this is Phase 5's last Day now, so the plan-auditor on
  Phase 5 and the outside review come after its close (H13.2). Its close also relabels the defects of
  Days 10 to 14 blind (`docs/procedure.md`, the close): Days 10 to 12 left that to Day 13, whose spec
  does not name it. The real pairs and trend ideas
  need not wait for it: it changes no strategy file and nothing the tester does.
- **Hand-off** H14.4 → Day 9's spec-auditor: a drawing's address gives no answer at all when the
  folder of prices lacks a day of the record (`chart.svg` raises `KeyError`, which `_drawing` does
  not catch). Taken by Day 9 (C09.13): the drawing answers 500 itself now.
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
- **Defect** D14.13 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · `app/page.py` was said to have 393 lines and Track C to make `app/drawings.py`, which Day 9 made.
- **Defect** D14.14 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · nothing said where the chart's data gets its prices; the one function that reads them returns SVG, so two rules would have stood twice.
- **Defect** D14.15 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · C14.5 gave no settings: at the file's own, a pair's three bands have no value on eight days.
- **Defect** D14.16 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · `_send` takes text, and `app/draw.js` read as text differs from its file in a Windows checkout.
- **Defect** D14.17 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · no line had a colour, so the library would draw every one in the same blue, and no criterion saw it.
- **Defect** D14.18 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · the rule for a short sale would have stood in two files.
- **Defect** D14.19 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · a test file that imports `app.points` at its top does not load on main, which `track-red.py` refuses.
- **Defect** D14.20 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · how the browser is found, started and stopped was not said.
- **Defect** D14.21 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · nothing checked that the chart works with the network off, or what `reading` holds.
- **Defect** D14.22 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · the page's title was named after a function that returns SVG.
- **Defect** D14.23 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · C14.9 left out a strategy file that cannot be read, and its text can hold a path of this computer.
- **Defect** D14.24 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · one track held seven criteria, likely over 400 lines; now Tracks C and D.
- **Defect** D14.25 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · no Day named the blind relabel of Phase 5, left by Days 10 to 12 to Day 13 (H14.3).
- **Defect** D14.26 — found: spec-change PR · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · the new chart hung on a list of links of its own, and a click on a chart, what a reader does first, still did nothing; no mark said which trade it was.
- **Defect** D14.27 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · the page kept Day 9's width limit and the chart's size was asked in fixed pixels, which no browser window tried gives.
- **Defect** D14.28 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · a click in the list of trades moved a chart that stood above the window.
- **Defect** D14.29 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · the reading stood under the chart, out of the window while the pointer was on the chart.
- **Defect** D14.30 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · the lines' names covered the newest marks.
- **Defect** D14.31 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · a second click on the same trade would have done nothing.
- **Defect** D14.32 — found: auditor · at: spec-change PR · cause: spec · made: Day 14 · catchable: spec-change PR · Verify left out four of the Day's test files, and six new Defect IDs were already taken.
- **Defect** D14.33 — found: track-reviewer · at: Track B brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief's list of texts that recorded breaks find in `app/chart.py` left out three of Day 8's.
- **Defect** D14.34 — found: track-reviewer · at: Track B brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief held only `app/points.py` to 60 lines a function, not the tests, and ran no size gate.
- **Defect** D14.35 — found: track-reviewer · at: Track B brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief's checks left out `tests.test_no_orders` and `tests.test_requirements`, which read every file of `app/`.
- **Defect** D14.36 — found: self · at: Track B build · cause: process · made: Day 14 · catchable: track-reviewer · the brief set no line budget, and the implementer's diff changed 401 lines, over the 400 a pull request may; the short sale's test was made shorter.
- **Defect** D14.37 — found: track-reviewer · at: Track B diff · cause: implementation · made: Day 14 · catchable: track-reviewer · the short sale's test compared the two marks as one list, whose report unittest cuts to `[N chars]`, so no break could be recorded on it.
- **Defect** D14.38 — found: track-reviewer · at: Track B diff · cause: implementation · made: Day 14 · catchable: track-reviewer · no test read the precision of a `CHART` line.
- **Defect** D14.39 — found: track-reviewer · at: Track C brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief set `app/page.py` at 391 lines and its routing at 392; a walrus line brought it to 391.
- **Defect** D14.40 — found: track-reviewer · at: Track C brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief named `tests/test_vendor.py`'s files with `ROOT /`, where its `ROOT` is a `str` of `os.path`.
- **Defect** D14.41 — found: track-reviewer · at: Track C brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief sent the implementer to "Room in `app/page.py`" and did not say that `_send`'s header argument is Track D's.
- **Defect** D14.42 — found: track-reviewer · at: Track C brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief put three cases and a cut folder in one test, past the 60 lines a function may hold.
- **Defect** D14.43 — found: track-reviewer · at: Track C diff · cause: implementation · made: Day 14 · catchable: track-reviewer · the cut folder's check printed the served text, which can hold a path of this computer.
- **Defect** D14.44 — found: track-reviewer · at: Track C diff · cause: process · made: Day 14 · catchable: track-reviewer · the PR's draft said every recorded break's text in `app/page.py` occurs once; two of Day 7's were gone before this track.
- **Defect** D14.45 — found: track-reviewer · at: Track C diff · cause: process · made: Day 14 · catchable: track-reviewer · the failure messages name a request's number, not its address, and the PR's draft said no departure.
- **Defect** D14.46 — found: track-reviewer · at: Track C diff · cause: implementation · made: Day 14 · catchable: track-reviewer · no test asked for an address that only begins like a script's, so the prefix check could go unseen.
- **Defect** D14.47 — found: track-reviewer · at: Track C diff · cause: implementation · made: Day 14 · catchable: track-reviewer · a price day missing from the file stopped C14.6's test on a `KeyError`, not an assertion.
- **Defect** D14.48 — found: track-reviewer · at: Track D brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief's credit test asked every `href` to start with `/`, which the list's `#trade-<n>` links do not.
- **Defect** D14.49 — found: track-reviewer · at: Track D brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief's seen-red `--expect` matched neither message of C14.8's tests, and passed only on another test's 404.
- **Defect** D14.50 — found: track-reviewer · at: Track D brief · cause: process · made: Day 14 · catchable: track-reviewer · two of the brief's tests asked for no 200 first, so on `main` they could fail for another reason than the 404.
- **Defect** D14.51 — found: track-reviewer · at: Track D brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief's line caps added up to more than its own total.
- **Defect** D14.52 — found: track-reviewer · at: Track D brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief kept Day 9's grid break text but not the other find texts of the functions it rewrote, nor said the break's report must be recorded again.
- **Defect** D14.53 — found: review · at: Track D diff · cause: implementation · made: Day 14 · catchable: track-reviewer · the list of trades paired entries and exits by their order in time, not by the trade's number.
- **Defect** D14.54 — found: self · at: Track D breaks · cause: implementation · made: Day 14 · catchable: track-reviewer · the header's and the list's assertions printed texts unittest shortens to `[N chars]`, so break.py refused their breaks.
- **Defect** D14.55 — found: track-reviewer · at: Track D diff · cause: process · made: Day 14 · catchable: track-reviewer · the PR's draft said four tests fail on `main` on a 404, where C14.8's fails on no image in a link, and gave the diff as about 390 lines, where it is 385.
- **Defect** D14.56 — found: track-reviewer · at: Track D diff · cause: implementation · made: Day 14 · catchable: track-reviewer · no test sees the page's `None` for a share with no file in the folder, the policy sent on the page only, the link back to the idea or the order of the page's parts.
- **Defect** D14.57 — found: CI · at: Track D PR · cause: process · made: Day 14 · catchable: track-reviewer · the PR left Day 9's recorded report of `a link in the grid` as it was, and CI's replay of earlier Days' breaks failed on it.
- **Defect** D14.58 — found: track-reviewer · at: Track E brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief's `drawn is empty` was also what a browser that never started would give, so a crash could pass for the red.
- **Defect** D14.59 — found: track-reviewer · at: Track E brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief's `subprocess.run(timeout=60)` kills Chrome's main process only; a child keeping the pipe open could hang the test past its limit.
- **Defect** D14.60 — found: track-reviewer · at: Track E brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief let a crosshair event with no pointer overwrite a trade's sentence, and named no URL, where `localhost` is cut off.
- **Defect** D14.61 — found: review · at: Track E diff · cause: implementation · made: Day 14 · catchable: track-reviewer · `draw` in `app/draw.js` was 95 lines, over the 60 a function may hold; `code-size.py` measures Python functions only.
- **Defect** D14.62 — found: track-reviewer · at: Track E diff · cause: implementation · made: Day 14 · catchable: track-reviewer · no test saw a short sale's words in the reading: the `#trade-2` case is BBRSI's, whose trades are all long.
- **Defect** D14.63 — found: track-reviewer · at: Track E diff · cause: implementation · made: Day 14 · catchable: track-reviewer · the credit's check looked for the word TradingView, which its text holds without the link.
- **Defect** D14.64 — found: track-reviewer · at: Track E diff · cause: implementation · made: Day 14 · catchable: track-reviewer · the script's `catch` wrote `the chart could not be drawn` for any error while drawing too, which the spec gives to data that does not come only.
- **Defect** D14.65 — found: track-reviewer · at: Track E diff · cause: process · made: Day 14 · catchable: track-reviewer · the PR's draft lacked three sections of the template and an `Oversized:` line.
- **Closed** on 2 Jan 2027: 14 of 14 ticked, 26 breaks in `specs/breaks/day-14.json` agree with
  the spec's `broken:` lines (`break-lines.py`). C14.11's eight test files are unedited since
  `674c2e6`, before the Day's tracks, and `tests/test_figure.py` changed by the one assertion C14.8
  replaces. Verify's two commands on the closing branch: `Ran 81 tests ... OK (skipped=1)`, the
  browser test skipped on a machine with none; CI ran it on #210.
- **H14.2, the maintainer's look: looked at on 2 Jan 2027, "looks good".** They had a dip idea and
  a pairs idea on invented prices, served on their computer with #219 in, and a list of what to try:
  the click, the days, zoom, drag, the pointer, trades in the list, the last one too. They answered
  for the whole and named no step, so no single one is recorded as tried. The days under the chart
  were cut off until #219, found while this look was prepared; its Defect lines are in
  `specs/changes/chart-dates.md`.
- **Hand-off** H14.6 → a short spec after this close, before the real BBRSI is locked: the
  maintainer asked at the look why BBRSI's chart has no RSI, and wants it under the price. It
  changes `strategies/bbrsi.py`, so the fingerprint of any idea locked on it.
- **Phase 5's blind relabel** (H14.3), Days 10 to 14, 219 Defect lines, by the defect-rater:
  stage agreed on 186, cause on 165, made on 216. Five causes change to `implementation` in their
  Day's Notes, a code or test fault found in a diff, as Day 9's close did: D10.29, D10.37, D11.32,
  D11.33, D12.11. Every other tag is kept; the reasons are in the closing PR.
- **Day 9's record.** #209 changed the recorded report of Day 9's `a link in the grid` (D14.57):
  bookkeeping for a criterion already ticked; C09.12's tick and evidence are unchanged.
- **Hand-off** H14.5 → the maintainer: the driver's reviewer's advice on the merged tracks, taken
  by no criterion: `LICENSE` and `NOTICE` are checked for a few words, not byte for byte (#206); no
  test covers `allow_nan=False` in the data's text or a script's 500 when the record cannot be read
  (#208); none sees the page's 404 for a share with no price file, the policy sent on the page
  only, the link back to the idea or the order of the page's parts (#209, D14.56); none covers
  `scrollIntoView`, `setVisibleLogicalRange`, a `#trade-<n>` that matches no trade or the
  `response.ok` branch (#210). Whether a later Day binds them is yours.
- **Defect** D14.66 — found: track-reviewer · at: Track A brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief's `seen-red.py --expect "vendor"` matched any failure of `tests.test_vendor`, an import error included, so it checked nothing; now `--expect "there is no vendor/"`. (#206 named it D14.33.)
- **Defect** D14.67 — found: track-reviewer · at: Track A brief · cause: process · made: Day 14 · catchable: track-reviewer · the brief's test listed a missing folder, so the red today would be a `FileNotFoundError` and the `seen red:` line would say `FAILED (errors=1)`, not the spec's reason; now it asserts the folder first with a fixed message. (#206 named it D14.34.)
- **Defect** D14.68 — found: self · at: Track A build · cause: environment · made: Day 14 · catchable: self · the implementer's environment had no ruff, so `tests/test_vendor.py` came back with one line `ruff format --check` refused; the main session installed ruff and formatted the file. (#206 named it D14.35.)
- **Defect** D14.69 — found: close · at: close · cause: process · made: Day 14 · catchable: self · Track A's three Defect lines (#206, D14.33 to D14.35) never reached the Notes, and Track B gave its own three the same IDs; the close found them by comparing each track PR's Defect lines with the Notes and added them as D14.66 to D14.68.
- **Defect** D14.70 — found: driver reviewer · at: Track E PR · cause: process · made: Day 14 · catchable: track-reviewer · #210's `Oversized:` line said 457 changed lines, with the self-check's "counted from the diff" ticked; the diff has 457 added and 2 removed, 459, as CI's "Diff stays reviewable" printed.
- **Defect** D14.71 — found: CI · at: close · cause: process · made: Day 14 · catchable: self · the close's Evidence line of C14.7 named the module `tests.test_chart_page` in backticks; the replay reads each as a test and failed "not defined"; the text-only rehearsal does not look up names. Now the line names the tests only.
- **Defect** D14.72 — found: driver reviewer · at: close · cause: process · made: Day 14 · catchable: self · the closing PR's relabel decisions kept `process` for "36" causes read in a brief, where the compare's output leaves 34 (54 cause disagreements, 5 changed, 15 named one by one), with "counted from a run" ticked.
