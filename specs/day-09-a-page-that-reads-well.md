# Day 09 — A page that reads well

**Phase:** 2 · **Depends on:** Day 8 · **Expected PRs:** 7

## Goal
A reader who knows no code can read an idea's page and its charts: plain words, the state at a
glance, rounded numbers beside the record's own, a list of trades, and a chart with a title,
dates, prices and a legend; every number shown still comes from the record.

## In scope
- A style block on every page, written by hand in a new `app/style.py`: no file, font or script
  from anywhere else.
- A new part of an idea's page, `data-part="summary"`, built in a new `app/summary.py`: the
  state, and the last test's numbers in plain words, rounded by `app/words.py`.
- The trades of each test, in a part that stays closed until it is opened.
- The drawing the page serves gets a frame, in a new `app/figure.py`: a title, days, closes and a
  legend around the drawing `app/chart.py` gives, which keeps its lines and marks.
- With `--prices`, the drawings of the idea's last test shown on its page, one small chart a share.
- An answer for a card or a test's record file that cannot be read (H08.3), and for a drawing
  whose folder of prices lacks a day of the test (H14.4).

## Out of scope
- The tables Day 7 built and the texts in them: they stay as the record gives them (C07.6, C07.7).
  The summary stands above the tables of the tests; C09.10 holds the tables' texts, not the place.
- The state in colour on `/`: C07.5's cells are compared as they are — a later Day, if wanted.
- A second panel under the price (the RSI with its buy and sell settings) and triangles for the
  marks: the panel needs a new part in a strategy file, and editing `strategies/bbrsi.py`
  changes the fingerprint of an idea locked on it — Day 13 adds the panel for pairs.
- The rest of H08.3: `%`-escapes in a name, `Allow: GET` on a 405, the query string, the default
  port — H09.2.
- Fake money on the page — Phase 3 (H08.2).

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | the style block, the words and the summary: C09.1–C09.4, C09.10 |
| B | | the trades of a test, and what cannot be read: C09.5, C09.6, C09.13 |
| C | | the frame of a drawing: C09.7–C09.9, C09.11 |
| D | | the small charts on an idea's page: C09.12 |

## The page, exactly

**The words.** `app/words.py` holds the label of each field the summary shows, and two functions.

| Field of the record | Label |
|---|---|
| `verdict` | Verdict |
| `trades` | Trades |
| `above_holding` | More than holding |
| `above_holding_costs_doubled` | More than holding, costs doubled |
| `holding` | Holding made |
| `luck` | Chance of luck |
| `limit` | Limit for luck |
| `try_number` | Try |
| `outcome` | Outcome |

`money(text)` takes an amount as the record holds it and gives it to the cent, half up, with a
comma every three digits: `123456.7800` → `123,456.78`, `-55.81` → `-55.81`, `793.125` →
`793.13`, `0` → `0.00`. `chance(number)` gives a chance as a percentage with two significant
digits and no exponent: `0.012345678` → `1.2%`, `0.05` → `5.0%`, `0.00062` → `0.062%`, `1.0` →
`100%`, `0.0` → `0%`. The two digits are those left after rounding: `0.0996` → `10%`. An amount
that rounds to nothing has no minus: `-0.004` → `0.00`. Both raise `ValueError` for a text that
is not a number, `nan` and `inf` with it.

**The summary.** `<section data-part="summary">` stands after the card's table. It holds:

- `<p data-part="state" class="…">` with the idea's state as `/` shows it, and the class `good`
  for the verdict `pass`, `bad` for `fail` and for a refused idea, `plain` for every other state.
  An idea stopped after its verdict keeps the verdict's class (`pass, stopped` is `good`).
- For an idea with a verdict, one `<div class="card" data-field="<field>" data-record="<the
  record's own text>">` for each of the seven fields of `FINAL_FIELDS` (`app/page.py`), in that
  order: its label in a `<span class="label">` and its value in a `<span class="value">`. The
  three amounts go through `money`, `luck` and `limit` through `chance`; `verdict` and `trades`
  are shown as they are. `data-record` is the text Day 7's table shows for the same field.
- For an idea with tries and no verdict, the cards of its last try: `try_number`, `trades`,
  `above_holding` (through `money`) and `outcome`.
- The settings of the last lock; when nothing is locked, of the last try, whose numbers the cards
  show; with no try either, of the card; as
  `<dl data-part="settings">` with one `<dt>` a setting (its name as the strategy file writes it)
  and its value in the `<dd>`; and the shares as one line, joined by `, `.
- An idea with no try has the state and the settings only.

**The trades.** After the summary, for each try and for the final test, in the record's order:
`<details data-part="trades-<test>">` with the test's name as in the chart links (`try-1`,
`final`), a `<summary>` reading `<test>: <n> trades`, and a table with one row a trade of the
test's record file, in the file's order: `share`, `bought`, `bought_at`, `sold`, `sold_at`,
`profit`, each the file's own text. No `open` attribute. It needs no `--prices`. A test whose
line of the record names no `file`, or whose file is not in the home, has no such part: the
homes Day 7's tests write hold no record file. When the file is there and cannot be read (it is
not JSON, is not an object, or lacks `trades`), the part holds the one line
`<test>: the record file cannot be read` as its `<summary>`, no table, and the page answers 200
as it does today.

**What cannot be read.** A card cannot be read when it is missing, is not JSON, is not an object
or has no `kind`. Where the shares are needed, for a drawing and for the links with `--prices`, a
card with no `shares` cannot be read either; without `--prices` such a card's page answers 200
as today. Day 7's own `quiet-dip` has none, and its try has no `settings`, `file` or `trades`:
nothing that runs without `--prices` may need them. A drawing answers 500 with `<test>: the
record file cannot be read` when that file is not JSON, is not an object, or lacks `days` or
`trades`, and 500 with
`<share>: the folder has no price for <day>`, the first such day, when the folder has no such day
of the test: `chart.svg` raises it as a `ValueError`, which `_drawing` answers already.

**Room in `app/page.py`.** It has 393 of the 400 lines a file may hold, and this Day adds calls to
it. Track B first moves `_charts` and `_drawing_text`, unchanged, to a new `app/drawings.py`;
`page.py` calls them there, and Track B adds the split to `tooling/path-map.json`.

**The frame.** `figure.framed(prices, strategy, settings, result, share, test)` gives the SVG
the server sends for `/idea/<name>/<test>/<share>.svg`. Its root is
`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 320">`, with no `preserveAspectRatio`,
so it keeps its shape in any window. Inside:

- `<text class="title">`: `<share> · <test> · <n> trades`, `n` the trades of that share in the
  record file.
- the plot: `<svg class="plot" x="60" y="30" width="560" height="240" viewBox="0 0 <days − 1>
  400" preserveAspectRatio="none" overflow="visible">`, holding the lines and marks `chart.svg` gives for the same
  arguments, each with the same class, points, `cx`, `cy`, `data-day` and `data-close`. A test of
  one day has the plot's `viewBox` `0 0 1 400`. In `chart.svg` each mark gets a stroke of its
  fill's colour, 6 wide, with `vector-effect="non-scaling-stroke"`: its `r` shrinks with the
  plot, and a try of 2,304 days would show specks.
- five `<text class="day">`: the test's first day, its last day and three between, at days
  number 0, ¼, ½, ¾ and 1 of `days − 1` rounded down, each `YYYY-MM-DD`, their `x` rising. A
  test of fewer than five days has one a day.
- three `<text class="close">`: the highest value drawn, the lowest and their middle, each
  to the cent, half up; the highest stands at the plot's top and the lowest at its bottom.
  `framed` works out the highest and lowest itself, over the closes and the lines as `chart.svg`
  does, and the middle in decimals from the two numbers' own texts: in floats
  `(24.0 + 19.99) / 2` is `21.994999999999997`, which half up gives `21.99`.
- one `<text class="legend">` for each kind drawn, in this order: `price`, each name of the
  strategy's `CHART`, `entry`, `exit`; each beside a mark of the colour `chart.svg` draws it in.

The whole text holds `http://` once, in the root's `xmlns`: the plot's `<svg>` repeats none.

**The small charts.** With `--prices`, an idea's page holds `<div data-part="chart-grid">` with
one `<img src="…svg" alt="<test> <share>">` for each share of the idea's last
test (the final test when there is one, the last try otherwise). The grid adds no `href`: Day 8's test counts the links to drawings. Day 8's list of links stays,
in a `<details data-part="all-charts">` with no `open`.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [x] C09.1 **new** — `/` and an idea's page each hold exactly one `<style` block, before
      the page's first visible element, and no `<link`, `@import` or `url(`. The block names the classes `good`, `bad`,
      `plain`, `card`, `label` and `value`. Red today: `/` holds no `<style`.
      Test: `StyleTest.test_one_block_and_nothing_from_outside`
      Plan: none — `plan.md` says what the page shows, not how it looks
      Evidence: `StyleTest.test_one_block_and_nothing_from_outside` (#110), seen red first on `4be54b6`'s code.
      broken: the style block left out of the head → AssertionError: False is not true : the list holds no <style
- [x] C09.2 **new** — `words.money` and `words.chance` give the texts of "The words" for
      their inputs, and each raises `ValueError` for `abc` and `nan`;
      `money` of `-0.004` is `0.00` and `chance` of `0.0996` is `10%`. Red today: there is no
      `app/words.py`.
      Test: `WordsTest.test_money` and `WordsTest.test_chance`
      Plan: P09 "Every number comes from tested code"
      Evidence: `WordsTest.test_money` and `WordsTest.test_chance` (#110), seen red first on `4be54b6`'s code (no `app/words.py`: `FAILED (errors=2)`).
      broken: an amount rounded half to even → AssertionError: '793.12' != '793.13'
- [x] C09.3 **new** — In the home of Day 7's six ideas, the page of the idea with a verdict has
      a summary with seven cards in the order of `FINAL_FIELDS`; each card's `data-record` equals,
      character for character, the text of the same field in the table `data-part="final"`, and
      its value equals `money` or `chance` of that text for the five numbers and the text itself
      for `verdict` and `trades`. No text inside the summary holds `_`, `{`, `[` or `"`, the
      settings' names apart. Red today: the page has no `data-part="summary"`.
      Test: `SummaryTest.test_cards_match_the_record`
      Plan: P21 "Every number on it matches the record"
      Evidence: `SummaryTest.test_cards_match_the_record` (#110), seen red first on `4be54b6`'s code.
      broken: a chance shown as money → AssertionError: '0.01' != '1.2%'
- [x] C09.4 **new** — The state's class is `good` on the page of the idea with the verdict
      `pass`, `bad` on the refused one's and on one whose verdict is `fail`, and `plain` on the
      proposed, the approved, the failed and the locked ones'; its text is the state `/` shows
      for that idea. The failed idea's summary has the four cards of its second try,
      and its settings read that try's `days`, 5, not the card's 3; the proposed one's has no card. Red today: no page has `data-part="state"`.
      Test: `SummaryTest.test_the_state_and_its_class` and `SummaryTest.test_the_last_try`
      Plan: P20 "ideas, verdicts"
      Evidence: `SummaryTest.test_the_state_and_its_class` and `SummaryTest.test_the_last_try` (#110), seen red first on `4be54b6`'s code.
      broken: a failed verdict shown plain → AssertionError: 'plain' != 'bad'
      broken: the first try shown in place of the last → AssertionError: Lists differ: ['1', '12', '-41.50', 'failed'] != ['2', '9', '-12.25', 'failed']
- [x] C09.5 **new** — For an idea with two tries and a final test whose record files the test
      writes with 3, 0 and 2 trades, its page has three `<details>` named `trades-try-1`,
      `trades-try-2` and `trades-final`, none with `open`, their summaries reading `try-1: 3
      trades`, `try-2: 0 trades` and `final: 2 trades`, and each row's six texts equal the file's
      for that trade. The server is started without `--prices`. The page of
      Day 7's idea with a verdict, whose home holds no record file, has no `trades-` part. With the
      final test's file as `not json`, and again as `{}`, the page answers 200 and `trades-final`
      reads `final: the record file cannot be read`. Red today: the page holds no `<details`.
      Test: `TradesTest.test_each_test_lists_its_trades`
      Plan: P21 "Every number on it matches the record"
      Evidence: `TradesTest.test_each_test_lists_its_trades` (#113), seen red first on `f0e4547`'s code.
      broken: a test's trades part shown open → AssertionError: True is not false : idea page three-tests trades-try-1 is open
      broken: a test with a file that cannot be read given no part → AssertionError: 'trades-final' not found in ['trades-try-1', 'trades-try-2'] : idea page three-tests final
      broken: a trades part that asks its file for days → AssertionError: Lists differ: ['try-1: 3 trades', 'try-2: the record file cannot be read', 'final: 2 trades'] != ['try-1: 3 trades', 'try-2: 0 trades', 'final: 2 trades']
- [x] C09.6 **new** — For an idea whose `card.json` is taken away, for one whose card is the
      text `not json`, and for one whose card is `{}`, `/idea/<name>` answers 500 with `<name>: the card cannot be read` and `/`
      answers 200 with that idea's row, its `kind` empty; with the server
      started with `--prices`, the address of a drawing of a test the record has answers 500
      with the same line; the other ideas' pages answer 200. The page
      of an idea whose card has a `kind` and no `shares`, and whose try has no `settings`,
      answers 200 without `--prices`, as today, and 500 with the same line with `--prices`. Red
      today: the server closes the connection with no answer, which the test reports as
      `the page gave no answer` (H08.3); only the idea's page for `{}` without `--prices`
      answers 200 today.
      Test: `UnreadableCardTest.test_a_card_that_cannot_be_read`
      Plan: P11 "Every idea is counted"
      Evidence: `UnreadableCardTest.test_a_card_that_cannot_be_read` (#113), seen red first on `f0e4547`'s code (`the page gave no answer`).
      broken: an unreadable card shown on the list as an error → AssertionError: False is not true : the page gave no answer: the list page
      broken: a card with no kind read as a card → AssertionError: 200 != 500 : idea page empty-card answered another status
- [x] C09.7 **new** — For the eight days of Day 2 drawn for `AAA`, the lines and marks inside
      the plot of `figure.framed` equal those of `chart.svg`: the same classes in the same
      order, the same `points`, `cx`, `cy`, `data-day` and `data-close`; the root's `viewBox` is
      `0 0 640 320` and it has no `preserveAspectRatio`; the plot's `viewBox` is `0 0 7 400`
      and its `overflow` `visible`. Each mark's `stroke` is its `fill`, with a `vector-effect` of
      `non-scaling-stroke`.
      Red today: there is no `app/figure.py`.
      Test: `FigureTest.test_the_plot_is_the_drawing`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
      Evidence: `FigureTest.test_the_plot_is_the_drawing` (#116), seen red first on `ac4a198`'s code (no `app/figure.py`).
      broken: a mark with no stroke of its colour → AssertionError: False is not true : a mark's stroke is not its fill
- [x] C09.8 **new** — The same drawing's title reads `AAA · try-1 · 2 trades`; its five days
      read 2024-01-02, 2024-01-03, 2024-01-05, 2024-01-09 and 2024-01-11 (days number 0, 1, 3, 5
      and 7 of Day 2's eight) with rising `x`; its three closes read `24.00`, `22.00` and `19.99`: the highest
      and the lowest of `AAA`'s eight closes and their middle, 21.995, rounded half up as money
      is everywhere here; the highest has the smallest `y`. A test of three days has three days' texts. Red today: there is no `app/figure.py`.
      Test: `FigureTest.test_title_days_and_closes` and `FigureTest.test_a_short_test`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
      Evidence: `FigureTest.test_title_days_and_closes` and `FigureTest.test_a_short_test` (#116), seen red first on `ac4a198`'s code (no `app/figure.py`).
      broken: the middle close worked out in floats → AssertionError: Lists differ: ['24.00', '21.99', '19.99'] != ['24.00', '22.00', '19.99']
      broken: five days drawn for a test of three → AssertionError: Lists differ: ['2024-01-02', '2024-01-02', '2024-01-03', '2024-01-03', '2024-01-04'] != ['2024-01-02', '2024-01-03', '2024-01-04']
- [x] C09.9 **new** — BBRSI's drawing has the five legend texts `price`, `lower`, `upper`,
      `entry`, `exit`, in that order; the drawing of a strategy with no `CHART` has three. Red
      today: there is no `app/figure.py`.
      Test: `FigureTest.test_the_legend`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
      Evidence: `FigureTest.test_the_legend` (#116), seen red first on `ac4a198`'s code (no `app/figure.py`).
      broken: a legend without the strategy's lines → AssertionError: Lists differ: ['price', 'entry', 'exit'] != ['price', 'lower', 'upper', 'entry', 'exit']
- [x] C09.10 **hold** — Day 7's and Day 8's tests pass with the summary, the trades and the
      style on the page, and `git diff --stat 9c04cc3 -- tests/test_page.py tests/test_chart.py
      tests/test_buttons.py` prints nothing: the record's own texts stay in their tables. To
      break: in `app/page.py`'s `_text`, give `luck` through `words.chance`, imported in the break;
      `IdeaPageTest.test_the_page_reads_the_record` fails.
      Plan: P21 "Every number on it matches the record"
      Evidence: the Verify block on `a33b50d` ran Day 7's and Day 8's tests green with the Day's tests (50 tests, OK), and `git diff --stat 9c04cc3 -- tests/test_page.py tests/test_chart.py tests/test_buttons.py` printed nothing; broken in #110.
      broken: luck given through chance in the record's table → AssertionError: '1.2%' != '0.012345678'
- [x] C09.11 **new** — Through `serve --prices`, a drawing linked from an idea's page is the
      framed one: its root's `viewBox` is `0 0 640 320`, it has a title, and it holds no
      `<script` and `http://` exactly once. Day 8's `tests/test_chart.py` passes unedited
      (C08.4, C08.5, C08.14). Red today: the root's `viewBox` is Day 8's,
      `0 0 <days − 1> 400`.
      Test: `FigureTest.test_the_server_sends_the_frame`
      Plan: P12 "stay on this computer"
      Evidence: `FigureTest.test_the_server_sends_the_frame` (#116), seen red first on `ac4a198`'s code (`viewBox is 0 0 2303 400`); Day 8's `tests/test_chart.py` passes unedited (the diff above is empty).
      broken: the server sends the drawing without its frame → AssertionError: False is not true : the drawing's root viewBox is 0 0 2303 400
      broken: a script in the framed drawing → AssertionError: False is not true : the drawing holds a script
- [x] C09.12 **new** — With `--prices`, the page of an idea with two tries and no verdict holds
      a `chart-grid` with one `<img>` for each share of its card, each `src` an address of
      `try-2` that answers 200 with the type `image/svg+xml`, and no `src` or `href` leaves
      `127.0.0.1`; with a verdict, the grid's are the final test's. The links to every test's
      drawings are inside `<details data-part="all-charts">`. The same home served
      again without `--prices` has no grid; the one test checks both, since the absence alone is
      true today. Red today: the page holds no `<img`.
      Test: `GridTest.test_the_last_test_is_shown`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
      Evidence: `GridTest.test_the_last_test_is_shown` (#119), seen red first on `5eb068c`'s code (`the page holds no <img`).
      broken: the list of every chart starts open → AssertionError: False is not true : the all-charts details starts open
      broken: a page with no test yet fails → FAILED (errors=1)
      broken: a link in the grid → AssertionError: False is not true : no image stands in a link to its try-2 chart
      broken: a grid on the page without prices → AssertionError: False is not true : the page without prices holds a grid
      broken: the grid shows the first test → AssertionError: False is not true : the grid's sources are not the try-2 drawings
- [x] C09.13 **new** — Through `serve --prices`, with one day of the test taken out of every
      share's file in the folder, the address of that test's drawing answers 500 with
      `<share>: the folder has no price for <day>`, naming that day; with the test's record file
      as `{}`, as `[]` and as `not json`, it answers 500 with `<test>: the record file cannot be
      read`. Red today: the server closes the connection with no answer to all but `not json`,
      which answers 500 with the reader's own text, `Expecting value: line 1 column 1 (char 0)`.
      Test: `UnreadableCardTest.test_a_drawing_that_cannot_be_made`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
      Evidence: `UnreadableCardTest.test_a_drawing_that_cannot_be_made` (#113), seen red first on `f0e4547`'s code (`the page gave no answer`).
      broken: a day the folder lacks not looked for → AssertionError: False is not true : the page gave no answer: drawing dip-chart final S01
      broken: a drawing's record file read without its days and trades → AssertionError: False is not true : the page gave no answer: drawing dip-chart final S01 of {}
      broken: the last day the folder lacks named, not the first → AssertionError: 'S01: the folder has no price for 2025-12-04' != 'S01: the folder has no price for 2025-12-02'

## Verify
```bash
python -m unittest tests.test_words tests.test_summary tests.test_trades tests.test_figure tests.test_page tests.test_chart tests.test_buttons tests.test_no_orders
git diff --stat 9c04cc3 -- tests/test_page.py tests/test_chart.py tests/test_buttons.py
```

## Notes
- **Provisional.** Written on 31 Dec 2026 with Days 10 to 13, from the page as it was seen in a
  browser that day and from [`notes/what-the-old-repositories-give.md`](../notes/what-the-old-repositories-give.md).
  The spec-auditor read it that day, before Track A, and its findings are D09.11 to D09.20,
  and its recheck of the fixes D09.22 to D09.26.
- **Why the record's tables stay.** C07.7 says the page "neither rounds nor works anything out
  again", and its test compares the texts. A rounded number is a second text beside the first,
  with the first in its `data-record`: nothing in force is replaced.
- `app/page.py` has 393 lines of the 400 a code file may hold, so the new parts are new files,
  and `page.py` only calls them. A rough build of the four tracks came to 409 lines, so Track B
  moves two functions out first. Recorded breaks of Day 7 and 8 whose text the Day's tracks move
  or repeat are replayed in the track that does it. In `app/chart.py` the break "a line's width
  stretched with the drawing" finds `vector-effect="non-scaling-stroke" ` with its space: write
  the mark's as the last attribute, before `/>`, so that the text still stands once.
- Day 7's recorded break "the empty home not said to have no ideas" (C07.4) reports the whole
  page, so the style block changes its report and CI's replay says `differs:`. Track A records it
  again in `specs/breaks/day-07.json`, with the `broken:` line under C07.4 to match; so does any
  later track that edits the block.
- The colours and sizes of the style block are those of the note's "Day 9" section. No test
  reads a colour: C09.1 checks that the block is there and brings nothing from outside.
- The drawing's lines stay `<polyline>` elements and its marks `<circle>`s: Day 8's tests count
  them. A legend's own mark is a `<rect>`, so no count changes.
- The small charts are the last test's only: each drawing loads the folder of prices again, and
  an idea with a try and a final test has 40.
- Faults in the notebooks' numbers the summary must not copy: a trade counted twice, as a buy
  and a sell; an average over shares that takes a share with few trades as zero. The summary
  works out nothing: `trades` is the record's.
- Picks up H08.3 in part (C09.5, C09.6) and H14.4 (C09.13).
- **Hand-off** H09.1 → Day 9's spec-auditor: what the track-reviewer's reading of this spec settled, to
  run rather than read: no Day 7 test compares the page's head or a whole page; its parser files
  a `data-field` under the innermost `data-part`, so the summary's cards do not reach `final`;
  a served drawing is read by class, so the frame's texts change no count; a missing card gets
  no answer today. Settled by the audit of 31 Dec 2026: it ran each Red today and broke the hold.
- **Hand-off** H09.2 → the maintainer: the rest of H08.3, unchecked still: `%`-escapes in a
  name are compared undecoded, a try of the record with no `outcome` (H07.3) is not looked at, escaping is checked on an idea's page only, `Allow: GET` on a
  405, the query string cut from the path, and the default port 8765.
- **Hand-off** H09.3 → the maintainer: Day 9 belongs to Phase 2, so Phase 2's last close is now
  this Day's. `CLAUDE.md`, `docs/workflow.md` and the three end-of-phase auditors' briefs still name Day 8.
- **Hand-off** H09.4 → Day 14's spec-auditor: `app/drawings.py` exists from this Day's Track B, so
  Day 14's "Room in `app/page.py`" and its move in Track C are out of date, and its text for a
  day the folder lacks is C09.13's already. Day 14's spec came in on a `day-14/spec-` branch, so
  the driver takes its audit as done, as it did Day 9's (D09.21): start the audit by hand.
- **Hand-off** H09.5 → Day 11's spec-auditor: the 393 lines it gives `app/page.py` are from before Day 9.
- **Hand-off** H09.6 → Day 13's spec-auditor: twenty small charts of a try took 4.85 s, six at a
  time, on invented prices: each loads the whole folder. A grid of forty takes about twice that.
- The new tests' files: `StyleTest` and `SummaryTest` in `tests/test_summary.py`, `WordsTest` in
  `tests/test_words.py`, `TradesTest` and `UnreadableCardTest` in `tests/test_trades.py`,
  `FigureTest` and `GridTest` in `tests/test_figure.py`. None goes into a file C09.10 keeps.
- **Closed** on 31 Dec 2026 on `a33b50d`: 13 of 13 criteria ticked, 12 `new` and 1 `hold`
  (C09.10), with the 25 `broken:` lines the tracks recorded with `break.py --record`
  (`break-lines.py --spec` read 0 of 0 before, 25 of 25 now). C09.2's `WordsTest.test_chance` has no
  break of its own; `WordsTest.test_money`, the criterion's other test, is broken. The Verify block ran 50 tests, OK, and its `git diff --stat` printed nothing.
- **Departures:** no criterion departs from its text. Three of the four tracks carry an
  `Oversized:` line (547, 692 and 406 changed lines; D09.32, D09.37), the repository's first; and
  C09.8's highest and lowest close are taken in `framed` itself, as the spec says, after the brief
  had them from `chart.drawn` (D09.42).
- **Relabelled blind** (Phase 2's last close, by H09.3 and `plan.md`'s "Days 7-9"; Day 9 only,
  52 Defect lines, Days 7 and 8 relabelled at Day 8's close): the defect-rater agrees on the stage
  of 42, the cause of 32 and the day of 52. The ten stage disagreements (D09.2 to D09.10, D09.21)
  are found at the spec-change PR, before it merged and before any code: kept, as D08.11 was; both
  readings are true of them. Of the 20 cause disagreements, five are tests that let wrong code pass,
  found in a track's diff (D09.38, D09.39, D09.44, D09.49, D09.50): changed to `implementation`
  here, as D07.14 was. Faults in a track's brief found before code (D09.27 to D09.30, D09.33,
  D09.34, D09.36, D09.42, D09.47, D09.48) are kept `process`, as Phase 1 and Day 8 kept them (H06.3,
  still open); D09.35, D09.46 and D09.52 (a test's report fitted to `seen-red.py` and `break.py`)
  keep `process`, as D04.18 and D07.11 did. D09.32 and D09.37 (rater: `process`) keep `spec`: the
  spec's track table is where a track's size is set, and nothing in it sized one.
- **Defect** D09.1 — found: spec-change PR · at: spec-change PR · cause: process · made: Day 09 ·
  catchable: spec-change PR · the five specs were committed on an area branch, `specs/days-09-to-13`;
  "Criteria keep their wording" refuses a spec added outside a `day-NN/spec-` branch, and
  `pre-push.py` said so before the PR opened. The gates were run after the writing, not before it.
  The branch is `day-09/spec-days-09-to-13` now.
- **Defect** D09.2 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 09 · catchable: spec-change PR · the trades part read each test's record file, and the homes Day 7's
  tests write hold none: five tests of `test_page.py` and `test_buttons.py` would have failed
  unedited. A test with no file has no trades part now.
- **Defect** D09.3 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 09 · catchable: spec-change PR · the grid wrapped each small chart in a link, and Day 8's
  `test_links_and_types` counts the links to drawings: four would have become six. The grid has
  no `href` now.
- **Defect** D09.4 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 09 · catchable: spec-change PR · C09.8 named neither the middle close nor its rounding: 21.995 is
  `21.99` by a float's format and `22.00` half up. It names the three texts now.
- **Defect** D09.5 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 09 · catchable: spec-change PR · C09.2 said twelve texts where "The words" gives nine.
- **Defect** D09.6 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 09 · catchable: spec-change PR · C09.11's Red today gave `0 0 564 400`, the final test's drawing only; a
  try's has 2,304 days.
- **Defect** D09.7 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 09 · catchable: spec-change PR · C09.6 left out a drawing's address, which reads the card unguarded too.
- **Defect** D09.8 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 09 · catchable: spec-change PR · `CardTest` is a class of `tests/test_ideas.py` already, and Verify named
  no file for four of the new test classes.
- **Defect** D09.9 — found: track-reviewer · at: spec-change PR · cause: spec · made: Day 09 · catchable: spec-change PR · H09.3 left out `docs/workflow.md`, which names Day 8 as Phase 2's end too.
- **Defect** D09.10 — found: track-reviewer · at: spec-change PR · cause: process · made: Day 09 ·
  catchable: spec-change PR · the PR's draft gave the two trial scripts 217 lines; they have 225.
- **Defect** D09.11 — found: auditor · at: audit · cause: spec · made: Day 09 · catchable: auditor ·
  C09.12's `test_no_prices_no_grid` was tagged `new` and passes on `main`: it checks an absence
  only. One test checks both sides now.
- **Defect** D09.12 — found: auditor · at: audit · cause: spec · made: Day 09 · catchable: auditor ·
  nothing said what a record file that cannot be read gives: `{}` or `not json` would have cost
  a page that answers today its answer. C09.5 says it now.
- **Defect** D09.13 — found: auditor · at: audit · cause: spec · made: Day 09 · catchable: auditor ·
  H14.4 was handed to this Day and no criterion took it: a drawing gets no answer when every
  file of the folder lacks a day of the test. C09.13 is new.
- **Defect** D09.14 — found: auditor · at: audit · cause: spec · made: Day 09 · catchable: auditor ·
  C09.6 did not say that a drawing's address needs `--prices` and a test the record has; without
  them it is 404 before the card is read.
- **Defect** D09.15 — found: auditor · at: audit · cause: spec · made: Day 09 · catchable: auditor ·
  C09.6 left out a card that is JSON and not a card (`{}`), named in H07.3; it gets no answer
  either.
- **Defect** D09.16 — found: auditor · at: audit · cause: spec · made: Day 09 · catchable: auditor ·
  `app/page.py` would have passed 400 lines within the Day (409 in a rough build); Track B moves
  two functions out first.
- **Defect** D09.17 — found: auditor · at: audit · cause: spec · made: Day 09 · catchable: auditor ·
  the summary took the card's settings when nothing is locked, beside the numbers of a try that
  ran with others (`late-dip`: 5 and 3 days).
- **Defect** D09.18 — found: auditor · at: audit · cause: spec · made: Day 09 · catchable: auditor ·
  the marks shrink with the plot to specks on a try's drawing, and the plot's edge cuts the last
  day's; no criterion looked at either.
- **Defect** D09.19 — found: auditor · at: audit · cause: spec · made: Day 09 · catchable: auditor ·
  C09.8's middle close is `21.99` when it is worked out in floats, half up or not; the spec asks
  for decimals now.
- **Defect** D09.20 — found: auditor · at: audit · cause: spec · made: Day 09 · catchable: auditor ·
  cases with no stated result: a stopped idea that passed, `-0.004`, `nan`, `0.0996`, a test of
  one day; and the summary's place was given in two ways.
- **Defect** D09.21 — found: self · at: spec-change PR · cause: process · made: Day 09 · catchable: self ·
  the pull request that wrote the specs (#104) came from a `day-09/spec-` branch, so the next
  step read "Track A", and the driver started it with no audit of the spec. The maintainer had
  it halted under two minutes in, before any commit.
- **Defect** D09.22 — found: auditor · at: recheck · cause: spec · made: Day 09 · catchable: auditor ·
  the style block changes the report of Day 7's recorded break of C07.4, which quotes the whole
  page; Track A's replay in CI would have failed. The first audit missed it.
- **Defect** D09.23 — found: auditor · at: recheck · cause: spec · made: Day 09 · catchable: auditor ·
  the fix of D09.12 left a drawing whose record file is `[]` with no answer, and gave `not json`
  two messages, one a page.
- **Defect** D09.24 — found: auditor · at: recheck · cause: spec · made: Day 09 · catchable: auditor ·
  C09.6's Red today was not true of `{}` without `--prices`, and no test held `quiet-dip`'s
  page, which a rough build broke with every existing test green.
- **Defect** D09.25 — found: auditor · at: recheck · cause: spec · made: Day 09 · catchable: auditor ·
  C09.10's break fails to import `words` where `page.py` does not, and reports an error in place
  of the comparison.
- **Defect** D09.26 — found: auditor · at: recheck · cause: spec · made: Day 09 · catchable: auditor ·
  lines left stale or short: H09.1's "Not settled", C09.2's nine texts, `specs/README.md`'s list
  of specs not audited, and the split's line in `tooling/path-map.json`.
- **Defect** D09.27 — found: track-reviewer · at: Track A brief · cause: process · made: Day 09 · catchable: track-reviewer ·
  the brief took a card's shown value from the table's text, so C09.10's break (`luck` through
  `chance` in `_text`) would have raised in the summary and closed the connection in place of the
  comparison (D09.25 again). The value now comes from the record's own value.
- **Defect** D09.28 — found: track-reviewer · at: Track A brief · cause: process · made: Day 09 · catchable: track-reviewer ·
  the brief's assertion messages named pages as `/idea/<name>`, which `seen-red.py` and
  `break.py` refuse as an absolute path; they now read `idea page <name>`.
- **Defect** D09.29 — found: track-reviewer · at: Track A brief · cause: process · made: Day 09 · catchable: track-reviewer ·
  `test_the_last_try` asserted the summary first, not the state of C09.4's Red today, and one
  combined seen-red run would have hidden it; it asserts the state first and runs alone.
- **Defect** D09.30 — found: track-reviewer · at: Track A brief · cause: process · made: Day 09 · catchable: track-reviewer ·
  the brief did not say where a test imports `app.words`; before the first assertion, the
  summary's test would have been red for the missing module, not the spec's reason.
- **Defect** D09.31 — found: track-reviewer · at: Track A brief · cause: process · made: Day 09 · catchable: track-reviewer ·
  the brief left out the new record of Day 7's break of C07.4, whose report quotes the whole
  page and so the style block; it is recorded again in this track.
- **Defect** D09.32 — found: self · at: Track A diff · cause: spec · made: Day 09 · catchable: spec-change PR ·
  Track A came to 547 changed lines, over the 400 a pull request may hold. 344 of them are
  its two test files, and nothing sized the track before it was built. It carries the
  repository's first `Oversized:` line, not a split that would part C09.3's and C09.4's tests
  from their code.
- **Defect** D09.33 — found: track-reviewer · at: Track B brief · cause: process · made: Day 09 · catchable: track-reviewer ·
  the brief's C09.13 test made a `TemporaryDirectory` and kept no reference to it, so it was removed
  at once and the home `_make_home` built in its place was never cleaned up. It keeps the object now.
- **Defect** D09.34 — found: track-reviewer · at: Track B brief · cause: process · made: Day 09 · catchable: track-reviewer ·
  the brief sent the change to `_drawing_text` to its step 4, which is `app/page.py`'s; it is step 5.
- **Defect** D09.35 — found: break on purpose · at: Track B diff · cause: process · made: Day 09 · catchable: track-reviewer ·
  the brief's tests compared a whole answer, status and body, to a 500: a break that left the page
  in its place reported unittest's shortened `[N chars]`, which `break.py` refuses, and the three
  record files of C09.13 failed under one message. The status is compared first now, and each
  file is named.
- **Defect** D09.36 — found: self · at: Track B diff · cause: process · made: Day 09 · catchable: track-reviewer ·
  the brief's C09.5 test came to 131 lines, over the 60 a function may hold (`code-size.py`); its
  home and two of its checks are helpers now.
- **Defect** D09.37 — found: self · at: Track B diff · cause: spec · made: Day 09 · catchable: spec-change PR · same-as: D09.32 ·
  Track B came to 692 changed lines, 444 of them its test file; nothing sized the track
  before it was built. It carries an `Oversized:` line.
- **Defect** D09.38 — found: track-reviewer · at: Track B diff · cause: implementation · made: Day 09 · catchable: track-reviewer ·
  C09.13's test took one day out of the folder, so an answer naming any day it lacks, not the
  first, passed. It takes two out now and expects the earlier.
- **Defect** D09.39 — found: track-reviewer · at: Track B diff · cause: implementation · made: Day 09 · catchable: track-reviewer ·
  every record file of C09.5's test held `days`, so a trades part that asked its file for `days`
  as a drawing does passed. `try-2`'s file holds `trades` only now.
- **Defect** D09.40 — found: track-reviewer · at: Track B diff · cause: process · made: Day 09 · catchable: track-reviewer ·
  the PR's draft said the moved functions stayed unchanged and every recorded break of Days 7
  to 9 found its text once, and gave the code as about 190 lines: `_drawing_text` takes the test
  and reads its file through `files.result`, two Day 7 breaks find nothing on `main` already,
  and the code is 209 lines.
- **Defect** D09.41 — found: track-reviewer · at: Track C brief · cause: process · made: Day 09 · catchable: track-reviewer ·
  the brief's test run left out `tests.test_no_orders` and `tests.test_buttons`, which the spec's
  Verify runs; `test_no_orders` reads `app/figure.py` and accepts the SVG namespace only whole.
- **Defect** D09.42 — found: track-reviewer · at: Track C brief · cause: process · made: Day 09 · catchable: track-reviewer ·
  the brief took the highest and lowest close from `chart.drawn` where the spec says `framed`
  works them out itself, and did not say so. The PR records it as a departure.
- **Defect** D09.43 — found: track-reviewer · at: Track C diff · cause: process · made: Day 09 · catchable: track-reviewer ·
  moving `chart.svg`'s end into `drawn` and stroking the marks left two of Day 8's breaks finding
  their text 0 and 2 times; "a line's width stretched with the drawing" is recorded again with a
  find that occurs once, and "a script in the drawing" is retired, with a new break in `app/figure.py`.
- **Defect** D09.44 — found: track-reviewer · at: Track C diff · cause: implementation · made: Day 09 · catchable: track-reviewer ·
  no test saw the legend leave out `entry` and `exit` for a share with no trade, nor the marks'
  stroke width of 6. `test_a_short_test` checks the first and `test_the_plot_is_the_drawing` the second now.
- **Defect** D09.45 — found: track-reviewer · at: Track C diff · cause: process · made: Day 09 · catchable: track-reviewer ·
  the PR's draft gave `app/figure.py` two lines over 88 characters (it has 12) and said `chart.svg`'s
  body moved unchanged, where its local `drawn` was renamed `values`.
- **Defect** D09.46 — found: self · at: Track C diff · cause: process · made: Day 09 · catchable: track-reviewer ·
  the implementer's server test used `assertEqual` for the root's `viewBox`, so the seen-red line
  showed unittest's diff and not the spec's Red today; it is an `assertTrue` with that message now.
- **Defect** D09.47 — found: track-reviewer · at: Track D brief · cause: process · made: Day 09 · catchable: track-reviewer ·
  the brief said `try_older` refuses only an idea not approved or locked; it also refuses one
  stopped or refused, a changed card and an unknown setting.
- **Defect** D09.48 — found: track-reviewer · at: Track D brief · cause: process · made: Day 09 · catchable: track-reviewer ·
  the brief left `tests/test_figure.py`'s docstring naming C09.7–C09.9 and C09.11 only, with
  `GridTest` in the file.
- **Defect** D09.49 — found: track-reviewer · at: Track D diff · cause: implementation · made: Day 09 · catchable: track-reviewer ·
  no test served an idea approved and not yet tried with prices: without `_grid`'s guard its page
  failed and nothing went red. The test serves one first now.
- **Defect** D09.50 — found: track-reviewer · at: Track D diff · cause: implementation · made: Day 09 · catchable: track-reviewer ·
  a link in the grid not ending in `.svg`, or the grid inside the closed list, passed the test. It
  checks both now.
- **Defect** D09.51 — found: track-reviewer · at: Track D diff · cause: process · made: Day 09 · catchable: track-reviewer ·
  the PR's draft said each small chart takes the frame's 640 by 320 (the drawing has no width or
  height, so its box sizes it) and that the tries' images are fetched (only try-2's are).
- **Defect** D09.52 — found: break on purpose · at: Track D diff · cause: process · made: Day 09 · catchable: track-reviewer ·
  the grid's sources were compared with `assertEqual`, whose report holds the addresses, which
  `break.py` refuses as paths; it is an `assertTrue` with a fixed message now.
