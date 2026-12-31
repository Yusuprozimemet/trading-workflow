# Day 09 — A page that reads well

**Phase:** 2 · **Depends on:** Day 8 · **Expected PRs:** 6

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
- An answer for a card that is missing or is not JSON (H08.3).

## Out of scope
- The tables Day 7 built and the texts in them: they stay as the record gives them (C07.6, C07.7).
  The summary stands above them — C09.10 holds it.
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
| B | | the trades of a test, and a card that cannot be read: C09.5, C09.6 |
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
`100%`, `0.0` → `0%`. Both raise `ValueError` for a text that is not a number.

**The summary.** `<section data-part="summary">` stands after the card's table. It holds:

- `<p data-part="state" class="…">` with the idea's state as `/` shows it, and the class `good`
  for the verdict `pass`, `bad` for `fail` and for a refused idea, `plain` for every other state.
- For an idea with a verdict, one `<div class="card" data-field="<field>" data-record="<the
  record's own text>">` for each of the seven fields of `FINAL_FIELDS` (`app/page.py`), in that
  order: its label in a `<span class="label">` and its value in a `<span class="value">`. The
  three amounts go through `money`, `luck` and `limit` through `chance`; `verdict` and `trades`
  are shown as they are. `data-record` is the text Day 7's table shows for the same field.
- For an idea with tries and no verdict, the cards of its last try: `try_number`, `trades`,
  `above_holding` (through `money`) and `outcome`.
- The settings of the last lock, or of the card when nothing is locked, as
  `<dl data-part="settings">` with one `<dt>` a setting (its name as the strategy file writes it)
  and its value in the `<dd>`; and the shares as one line, joined by `, `.
- An idea with no try has the state and the settings only.

**The trades.** After the summary, for each try and for the final test, in the record's order:
`<details data-part="trades-<test>">` with the test's name as in the chart links (`try-1`,
`final`), a `<summary>` reading `<test>: <n> trades`, and a table with one row a trade of the
test's record file, in the file's order: `share`, `bought`, `bought_at`, `sold`, `sold_at`,
`profit`, each the file's own text. No `open` attribute. It needs no `--prices`. A test whose
line of the record names no `file`, or whose file is not in the home, has no such part: the
homes Day 7's tests write hold no record file.

**The frame.** `figure.framed(prices, strategy, settings, result, share, test)` gives the SVG
the server sends for `/idea/<name>/<test>/<share>.svg`. Its root is
`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 320">`, with no `preserveAspectRatio`,
so it keeps its shape in any window. Inside:

- `<text class="title">`: `<share> · <test> · <n> trades`, `n` the trades of that share in the
  record file.
- the plot: `<svg class="plot" x="60" y="30" width="560" height="240" viewBox="0 0 <days − 1>
  400" preserveAspectRatio="none">`, holding the lines and marks `chart.svg` gives for the same
  arguments, each with the same class, points, `cx`, `cy`, `data-day` and `data-close`.
- five `<text class="day">`: the test's first day, its last day and three between, at days
  number 0, ¼, ½, ¾ and 1 of `days − 1` rounded down, each `YYYY-MM-DD`, their `x` rising. A
  test of fewer than five days has one a day.
- three `<text class="close">`: the highest value drawn, the lowest and their middle, each
  to the cent, half up; the highest stands at the plot's top and the lowest at its bottom.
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
- [ ] C09.1 **new** — `/` and an idea's page each hold exactly one `<style` block, in the page's
      head, and no `<link`, `@import` or `url(`. The block names the classes `good`, `bad`,
      `plain`, `card`, `label` and `value`. Red today: `/` holds no `<style`.
      Test: `StyleTest.test_one_block_and_nothing_from_outside`
      Plan: none — `plan.md` says what the page shows, not how it looks
- [ ] C09.2 **new** — `words.money` and `words.chance` give the nine texts of "The words" for
      their inputs, and each raises `ValueError` for `abc`. Red today: there is no `app/words.py`.
      Test: `WordsTest.test_money` and `WordsTest.test_chance`
      Plan: P09 "Every number comes from tested code"
- [ ] C09.3 **new** — In the home of Day 7's six ideas, the page of the idea with a verdict has
      a summary with seven cards in the order of `FINAL_FIELDS`; each card's `data-record` equals,
      character for character, the text of the same field in the table `data-part="final"`, and
      its value equals `money` or `chance` of that text for the five numbers and the text itself
      for `verdict` and `trades`. No text inside the summary holds `_`, `{`, `[` or `"`, the
      settings' names apart. Red today: the page has no `data-part="summary"`.
      Test: `SummaryTest.test_cards_match_the_record`
      Plan: P21 "Every number on it matches the record"
- [ ] C09.4 **new** — The state's class is `good` on the page of the idea with the verdict
      `pass`, `bad` on the refused one's and on one whose verdict is `fail`, and `plain` on the
      proposed, the approved, the failed and the locked ones'; its text is the state `/` shows
      for that idea. The failed idea's summary has the four cards of its second try; the
      proposed one's has no card. Red today: no page has `data-part="state"`.
      Test: `SummaryTest.test_the_state_and_its_class` and `SummaryTest.test_the_last_try`
      Plan: P20 "ideas, verdicts"
- [ ] C09.5 **new** — For an idea with two tries and a final test whose record files the test
      writes with 3, 0 and 2 trades, its page has three `<details>` named `trades-try-1`,
      `trades-try-2` and `trades-final`, none with `open`, their summaries reading `try-1: 3
      trades`, `try-2: 0 trades` and `final: 2 trades`, and each row's six texts equal the file's
      for that trade. The server is started without `--prices`. The page of
      Day 7's idea with a verdict, whose home holds no record file, has no `trades-` part. Red
      today: the page holds no `<details`.
      Test: `TradesTest.test_each_test_lists_its_trades`
      Plan: P21 "Every number on it matches the record"; P11 "Every idea is counted"
- [ ] C09.6 **new** — For an idea whose `card.json` is taken away, and for one whose card is the
      text `not json`, `/idea/<name>` answers 500 with `<name>: the card cannot be read` and `/`
      answers 200 with that idea's row, its `kind` empty; a drawing's address of that idea answers 500 with the same
      line; the other ideas' pages answer 200. Red
      today: the server closes the connection with no answer, which the test reports as
      `the page gave no answer` (H08.3).
      Test: `UnreadableCardTest.test_a_card_that_cannot_be_read`
      Plan: P11 "Every idea is counted"
- [ ] C09.7 **new** — For the eight days of Day 2 drawn for `AAA`, the lines and marks inside
      the plot of `figure.framed` equal those of `chart.svg`: the same classes in the same
      order, the same `points`, `cx`, `cy`, `data-day` and `data-close`; the root's `viewBox` is
      `0 0 640 320` and it has no `preserveAspectRatio`; the plot's `viewBox` is `0 0 7 400`.
      Red today: there is no `app/figure.py`.
      Test: `FigureTest.test_the_plot_is_the_drawing`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
- [ ] C09.8 **new** — The same drawing's title reads `AAA · try-1 · 2 trades`; its five days
      read 2024-01-02, 2024-01-03, 2024-01-05, 2024-01-09 and 2024-01-11 (days number 0, 1, 3, 5
      and 7 of Day 2's eight) with rising `x`; its three closes read `24.00`, `22.00` and `19.99`: the highest
      and the lowest of `AAA`'s eight closes and their middle, 21.995, rounded half up as money
      is everywhere here; the highest has the smallest `y`. A test of three days has three days' texts. Red today: there is no `app/figure.py`.
      Test: `FigureTest.test_title_days_and_closes` and `FigureTest.test_a_short_test`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
- [ ] C09.9 **new** — BBRSI's drawing has the five legend texts `price`, `lower`, `upper`,
      `entry`, `exit`, in that order; the drawing of a strategy with no `CHART` has three. Red
      today: there is no `app/figure.py`.
      Test: `FigureTest.test_the_legend`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"
- [ ] C09.10 **hold** — Day 7's and Day 8's tests pass with the summary, the trades and the
      style on the page, and `git diff --stat 9c04cc3 -- tests/test_page.py tests/test_chart.py
      tests/test_buttons.py` prints nothing: the record's own texts stay in their tables. To
      break: in `app/page.py`'s `_text`, give `luck` through `words.chance`;
      `IdeaPageTest.test_the_page_reads_the_record` fails.
      Plan: P21 "Every number on it matches the record"
- [ ] C09.11 **new** — Through `serve --prices`, a drawing linked from an idea's page is the
      framed one: its root's `viewBox` is `0 0 640 320`, it has a title, and it holds no
      `<script` and `http://` exactly once. Day 8's `tests/test_chart.py` passes unedited
      (C08.4, C08.5, C08.14). Red today: the root's `viewBox` is Day 8's,
      `0 0 <days − 1> 400`.
      Test: `FigureTest.test_the_server_sends_the_frame`
      Plan: P12 "stay on this computer"
- [ ] C09.12 **new** — With `--prices`, the page of an idea with two tries and no verdict holds
      a `chart-grid` with one `<img>` for each share of its card, each `src` an address of
      `try-2` that answers 200 with the type `image/svg+xml`, and no `src` or `href` leaves
      `127.0.0.1`; with a verdict, the grid's are the final test's. The links to every test's
      drawings are inside `<details data-part="all-charts">`. Without `--prices` there is no
      grid. Red today: the page holds no `<img`.
      Test: `GridTest.test_the_last_test_is_shown` and `GridTest.test_no_prices_no_grid`
      Plan: P20 "charts (the price with its bands and the entry and exit marks)"

## Verify
```bash
python -m unittest tests.test_words tests.test_summary tests.test_trades tests.test_figure tests.test_page tests.test_chart tests.test_buttons
git diff --stat 9c04cc3 -- tests/test_page.py tests/test_chart.py tests/test_buttons.py
```

## Notes
- **Provisional.** Written on 31 Dec 2026 with Days 10 to 13, from the page as it was seen in a
  browser that day and from [`notes/what-the-old-repositories-give.md`](../notes/what-the-old-repositories-give.md).
  Not read by the spec-auditor: it reads this spec at the start of the Day.
- **Why the record's tables stay.** C07.7 says the page "neither rounds nor works anything out
  again", and its test compares the texts. A rounded number is a second text beside the first,
  with the first in its `data-record`: nothing in force is replaced.
- `app/page.py` has 393 lines of the 400 a code file may hold, so the new parts are new files,
  and `page.py` only calls them.
- The colours and sizes of the style block are those of the note's "Day 9" section. No test
  reads a colour: C09.1 checks that the block is there and brings nothing from outside.
- The drawing's lines stay `<polyline>` elements and its marks `<circle>`s: Day 8's tests count
  them. A legend's own mark is a `<rect>`, so no count changes.
- The small charts are the last test's only: each drawing loads the folder of prices again, and
  an idea with a try and a final test has 40.
- Faults in the notebooks' numbers the summary must not copy: a trade counted twice, as a buy
  and a sell; an average over shares that takes a share with few trades as zero. The summary
  works out nothing: `trades` is the record's.
- Picks up H08.3 in part (C09.6).
- **Hand-off** H09.1 → Day 9's spec-auditor: what the track-reviewer's reading of this spec settled, to
  run rather than read: no Day 7 test compares the page's head or a whole page; its parser files
  a `data-field` under the innermost `data-part`, so the summary's cards do not reach `final`;
  a served drawing is read by class, so the frame's texts change no count; a missing card gets
  no answer today. Not settled: each Red today, and each hold's break.
- **Hand-off** H09.2 → the maintainer: the rest of H08.3, unchecked still: `%`-escapes in a
  name are compared undecoded, escaping is checked on an idea's page only, `Allow: GET` on a
  405, the query string cut from the path, and the default port 8765.
- **Hand-off** H09.3 → the maintainer: Day 9 belongs to Phase 2, so Phase 2's last close is now
  this Day's. `CLAUDE.md`, `docs/workflow.md` and the three end-of-phase auditors' briefs still name Day 8.
- The new tests' files: `StyleTest` and `SummaryTest` in `tests/test_summary.py`, `WordsTest` in
  `tests/test_words.py`, `TradesTest` and `UnreadableCardTest` in `tests/test_trades.py`,
  `FigureTest` and `GridTest` in `tests/test_figure.py`. None goes into a file C09.10 keeps.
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
