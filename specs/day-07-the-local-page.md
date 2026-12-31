# Day 07 — The local page: every idea and every verdict

**Phase:** 2 · **Depends on:** Day 6 · **Expected PRs:** 5

## Goal
One page on this computer shows every idea of a home with its state, its tries and its verdict,
each number as the record holds it, and answers no other computer.

## In scope
- `app/page.py`: the server and the pages. `app/__main__.py`: the command `serve`.

## Out of scope
- Charts, and the buttons to approve or stop — Day 8. This Day's page only shows.
- The portfolio and the daily report — Phase 6. Fake money — Phase 3.
- A login: the page answers this computer only, and whoever sits at it may read it.
- A public page with results: left out on purpose (`plan.md`, "For later").

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | the server that stays local: C07.1–C07.4 |
| B | | the list and the broken record: C07.5, C07.11 |
| C | | an idea's page and its numbers: C07.6–C07.10 |

Track A's `/` answers `no ideas yet` for a home with no record and, for any other home, a page
that names no idea; every `/idea/<name>` gets 404 in Track A, and Track A does not read the
record's lines, so a broken chain changes nothing yet. Track B lists the ideas and shows the
broken chain on `/` and `/idea/<name>`; Track C answers an idea's page with 200. So C07.5 and
C07.11 are red at Track B's start, and C07.6 to C07.10 at Track C's.

## The page, exactly

`python -m app serve --home <home> [--port 8765]` starts a server of the standard library on
`127.0.0.1` and prints `the page is at http://127.0.0.1:8765/`. The address is not a setting.

- A request is answered only when its `Host` header is `127.0.0.1:<port>`; any other, `localhost`
  and `127.0.0.1` with no port too, or none, gets 403 and the text
  `this page answers this computer only`.
- For `GET`, `POST`, `PUT` and `DELETE`, the checks come in this order: the `Host` header
  (403), the method (405), the record (500), the path (404). So a wrong `Host` with `POST` gets
  403, and a broken chain with `/idea/not-there` gets 500.
- `/` lists every idea in the order proposed: its name, kind, state, number of tries and, with a
  verdict, the verdict. The state is the word `ideas._state` gives the idea's last event:
  `proposed`, `approved`, `failed` or `good enough` (its last try), `refused: <reason>`, `locked`,
  `opened, no verdict`, or the verdict (`pass`, `fail`, `not enough evidence`). Above the list,
  one line counts them:
  `6 ideas: 1 pass, 0 fail, 0 not enough evidence, 1 refused, 4 not yet tested`. "Not yet tested"
  is every idea without a verdict and not refused. The line says `ideas` whatever the count.
- `/idea/<name>` shows the card (rule, reason, pass mark, strategy, settings, shares), each try
  (number, day, settings, trades, profit above holding, good enough or failed), the lock (day,
  settings, the fingerprint's first 12 digits), and the final test: the verdict, trades, profit
  above holding after costs and with costs doubled, holding's profit, the chance of luck and the
  limit. A refused idea shows its reason.
- Every number is the record's own text, not worked out again. Each stands in an element that names
  it, `<td data-field="above_holding">793.12</td>`, the names being the record's line's fields
  (a try's: `try_number`, `day`, `settings`, `trades`, `above_holding`, `outcome`; the lock's:
  `day`, `try_number`, `settings`, `fingerprint`; the verdict's: `verdict`, `trades`,
  `above_holding`, `above_holding_costs_doubled`, `holding`, `luck`, `limit`). A field held as a
  JSON string is shown as that string; one held as a JSON number (`trades`, `try_number`, `luck`,
  `limit`) as Python's `str` of the number `json` reads; `settings` as
  `json.dumps(settings, sort_keys=True)`; the fingerprint as its first 12 digits.
- Each try stands in an element `data-try="<n>"`, the lock in one `data-part="lock"` and the final
  test in one `data-part="final"`, so a field that a try and the verdict both have is told apart
  by the element around it. The card is read from `ideas/<name>/card.json` in the home. An idea
  whose last event is `proposed` shows `not yet approved` under its card.
- The pages are built by Python, with no script and nothing fetched from another address. Every
  text from a card or the record is escaped.
- Each request reads the record again; a broken chain (Day 5) gives a page that says
  `record.jsonl: the chain breaks at line 4` and shows no idea.
- Only `GET` is answered: `POST`, `PUT` and `DELETE` get 405. Other methods are not settled
  here (`http.server` answers 501 to a method it has no handler for). An unknown path, or an
  idea not in the record, gets 404.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [x] C07.1 **new** — The server `serve` starts is bound to `127.0.0.1`: its
      `server_address[0]` reads `127.0.0.1`, never `0.0.0.0` or the computer's name; `serve` has
      no option for the address: `python -m app serve --help` exits 0 and its text holds no
      `--host`, and `serve --home <home> --host 0.0.0.0` exits 2, before anything listens, with
      `unrecognized arguments: --host 0.0.0.0` in its error. Red today: there is no
      `app/page.py`, and `serve` is an `invalid choice` (its `--help` exits 2).
      Test: `LocalOnlyTest.test_bound_to_this_computer` and `LocalOnlyTest.test_no_host_option`
      Plan: P21 "it cannot be opened from another computer"
      Evidence: `LocalOnlyTest.test_bound_to_this_computer` and `LocalOnlyTest.test_no_host_option` (#75), seen red first on `516e855`'s code.
      broken: the server bound to every address → AssertionError: '0.0.0.0' != '127.0.0.1'
      broken: serve given an address option → AssertionError: False is not true : serve --help names --host
- [x] C07.2 **new** — A request with the `Host` header `192.168.1.20:8765`, `example.com`,
      `localhost:<port>`, or none, gets 403 and `this page answers this computer only`, for `/` and
      for `/idea/<name>`, and no name or number of an idea is in the answer. With
      `127.0.0.1:<port>`, `/` gets 200. Red today: there is no server.
      Test: `LocalOnlyTest.test_other_host_names_are_refused`
      Plan: P21 "it cannot be opened from another computer"
      Evidence: `LocalOnlyTest.test_other_host_names_are_refused` (#75), seen red first on `516e855`'s code.
      broken: the Host check taken out → AssertionError: 200 != 403
- [x] C07.3 **new** — `POST`, `PUT` and `DELETE` on `/` and on `/idea/<name>` get 405, and the
      record's bytes are the same after them. `/nothing` and `/idea/not-there` get 404. Red today:
      there is no server.
      Test: `LocalOnlyTest.test_only_get` and `LocalOnlyTest.test_not_found`
      Plan: P20 "One page on this computer"
      Evidence: `LocalOnlyTest.test_only_get` and `LocalOnlyTest.test_not_found` (#75), seen red first on `516e855`'s code.
      broken: every method answered as GET → AssertionError: 200 != 405
      broken: an unknown path answered 200 → AssertionError: 200 != 404
- [x] C07.4 **new** — `python -m app serve --home <home> --port 0` prints
      `the page is at http://127.0.0.1:<port>/` with the port it got, and `/` answers there. With a
      home that has no record, `/` says `no ideas yet`. Red today: `app` knows no `serve`.
      Test: `ServeCommandTest.test_prints_the_address` and `ServeCommandTest.test_empty_home`
      Plan: P20 "One page on this computer"
      Evidence: `ServeCommandTest.test_prints_the_address` and `ServeCommandTest.test_empty_home` (#75), seen red first on `516e855`'s code.
      broken: the address printed without a flush → AssertionError: serve printed no line within 30 seconds
      broken: the empty home not said to have no ideas → AssertionError: 'no ideas yet' not found in '<!doctype html>\n<meta charset="utf-8">\n<title>ideas</title>\n<meta name="viewport" content="width=device-width">\n<style>\n:root { --ink: #fff; --soft: #a3a3a3; --rule: #2b2b2b; --line: #7db4ff; }\n* { box-sizing: border-box; }\nbody { background: #000; color: var(--ink); font: 17px/1.5 "Bricolage Grotesque", system-ui, sans-serif; width: min(66rem, 100% - 3rem); margin: 0 auto; padding: 2rem 0 6rem; }\na { color: inherit; text-underline-offset: 0.25em; text-decoration-thickness: 1px; }\na:hover, summary:hover { color: var(--line); }\n:focus-visible { outline: 2px solid var(--line); outline-offset: 4px; }\nh1 { font-size: clamp(2.5rem, 8vw, 5rem); line-height: 1; letter-spacing: -0.045em; margin: 2.5rem 0 1.5rem; overflow-wrap: anywhere; }\nh2 { font-size: clamp(1.625rem, 3.4vw, 2.25rem); line-height: 1.1; letter-spacing: -0.03em; margin: 4rem 0 1.25rem; }\np { max-width: 42rem; }\n.note, .shares { color: var(--soft); }\n.good { background: #12351f; color: #86efac; }\n.bad { background: #451519; color: #fca5a5; }\n.plain { background: var(--rule); color: var(--ink); }\n.good, .bad, .plain { display: inline-block; margin: 0 0 1.5rem; padding: 0.25rem 1rem; border-radius: 2rem; font-size: 1.375rem; font-weight: 700; }\n.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 14rem), 1fr)); gap: 1.5rem; }\n.card { padding-top: 0.75rem; border-top: 2px solid var(--line); }\n.label { display: block; color: var(--soft); font-size: 1rem; }\n.value { display: block; font-size: 1.75rem; font-weight: 700; letter-spacing: -0.02em; }\ndl { display: flex; flex-wrap: wrap; gap: 0.5rem 2rem; }\ndt { color: var(--soft); }\ndt, dd { display: inline; margin: 0; }\ndd { margin-right: 1rem; }\nform { display: inline-block; margin: 1rem 1rem 0 0; }\nbutton { padding: 0.375rem 1.25rem; border: 1px solid var(--line); border-radius: 2rem; background: none; color: var(--ink); font: inherit; cursor: pointer; }\nbutton:hover { background: var(--line); color: #000; }\ndiv[data-part^=chart] { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 24rem), 1fr)); gap: 1rem; }\ndiv[data-part^=chart] img { display: block; width: 100%; height: auto; }\ndetails { padding: 0.75rem 0; border-top: 1px solid var(--rule); overflow-x: auto; }\nsummary { cursor: pointer; }\ntable { border-collapse: collapse; margin: 1rem 0 2rem; font-size: 1rem; }\ncaption { padding-bottom: 0.5rem; font-size: 1.25rem; font-weight: 700; text-align: left; }\nth { color: var(--soft); font-weight: 400; }\nth, td { padding: 0.375rem 1.5rem 0.375rem 0; border-bottom: 1px solid var(--rule); text-align: left; vertical-align: top; }\ntd[data-field=day] { white-space: nowrap; }\n</style>\n<p>nothing here</p>\n'
      broken: a home with a record said to have no ideas → AssertionError: False is not true : a home with a record has no ideas
- [x] C07.5 **new** — For a home with six ideas, written by the test as card files and
      `record.add` lines in a sound chain with invented numbers (no prices are run): one
      proposed, one approved, one failed after 2 tries, one refused, one locked, one with the
      verdict `pass`, `/` lists the six in the order
      proposed, each with its state and number of tries, and the line
      `6 ideas: 1 pass, 0 fail, 0 not enough evidence, 1 refused, 4 not yet tested`. Red at
      Track B's start: Track A's `/` names no idea. The same home serves C07.6 to C07.11.
      Test: `ListPageTest.test_every_idea_and_the_count`
      Plan: P20 "ideas, verdicts"; P11 "failures included"
      Evidence: `ListPageTest.test_every_idea_and_the_count` (#76), seen red first on `2711d15`'s code.
      broken: the refused ideas not counted → AssertionError: False is not true : the page does not count the six ideas
      broken: the state taken from an idea's first event → AssertionError: 'proposed' != 'pass'
- [x] C07.6 **new** — `/idea/<name>` of the idea with a verdict holds, each in the element named for
      it inside `data-part="final"`: `verdict`, `trades`, `above_holding`,
      `above_holding_costs_doubled`, `holding`, `luck` and `limit`; and inside each
      `data-try="<n>"` its `try_number`, `settings`, `trades` and `above_holding`. Each text
      equals the record's value for that name as "The page, exactly" renders it, character for
      character. Red at Track C's start: an idea's page gets 404.
      Test: `IdeaPageTest.test_every_number_matches_the_record`
      Plan: P21 "Every number on it matches the record"
      Evidence: `IdeaPageTest.test_every_number_matches_the_record` (#79), seen red first on `c0e247f`'s code.
      broken: a number shown as a float → AssertionError: '1.0' != '1'
- [x] C07.7 **new** — In a home written by the test, whose `verdict` line holds the string
      `"above_holding": "123456.7800"` and the number `"luck": 0.012345678` in a sound chain, the
      page's `above_holding` reads `123456.7800` and its `luck` `0.012345678`: the page reads the
      record and neither rounds nor works anything out again. Red at Track C's start: an idea's
      page gets 404.
      Test: `IdeaPageTest.test_the_page_reads_the_record`
      Plan: P21 "Every number on it matches the record"; P09 "Every number comes from tested code"
      Evidence: `IdeaPageTest.test_the_page_reads_the_record` (#79), seen red first on `c0e247f`'s code.
      broken: a number rounded to 4 places → AssertionError: '0.0123' != '0.012345678'
- [x] C07.8 **new** — The pages of the refused idea and of the failed one show the reason and the
      two failed tries; the page of the proposed one shows the card and `not yet approved`. Red
      at Track C's start: an idea's page gets 404.
      Test: `IdeaPageTest.test_refused_failed_and_proposed`
      Plan: P11 "Every idea is counted"
      Evidence: `IdeaPageTest.test_refused_failed_and_proposed` (#79), seen red first on `c0e247f`'s code.
      broken: a proposed idea not said to be not yet approved → AssertionError: False is not true : the proposed idea is not said to be not yet approved
- [x] C07.9 **new** — A card whose `reason` is `<script>alert(1)</script> & more` is shown as that
      text: the answer holds `&lt;script&gt;` and no `<script`. Red at Track C's start: an idea's
      page gets 404.
      Test: `IdeaPageTest.test_text_is_escaped`
      Plan: none — a fault of a page that `plan.md` does not name
      Evidence: `IdeaPageTest.test_text_is_escaped` (#79), seen red first on `c0e247f`'s code.
      broken: a cell's text not escaped → AssertionError: False is not true : the page holds a script tag
- [x] C07.10 **new** — `/` and the six ideas' pages each answer 200, and none of the seven holds
      `<script`, `http://` or `https://`, or a `src=` or `href=` that leaves `127.0.0.1`: the page
      works with the network off and sends nothing out. Red at Track C's start: an idea's page
      gets 404.
      Test: `IdeaPageTest.test_nothing_from_another_address`
      Plan: P12 "stay on this computer"
      Evidence: `IdeaPageTest.test_nothing_from_another_address` (#79), seen red first on `c0e247f`'s code.
      broken: the way back linked to another address → AssertionError: False is not true : calm-dip holds http://
- [x] C07.11 **new** — After a number is changed in line 3 of the record, `/` and `/idea/<name>`
      answer 500 with `record.jsonl: the chain breaks at line 4` and no idea's name. After the line
      is put back, the next request shows the ideas again, with no restart. Red at Track B's
      start: Track A reads no line of the record, so `/` answers 200.
      Test: `IdeaPageTest.test_a_changed_record_shows_nothing`
      Plan: P11 "Every idea is counted"
      Evidence: `IdeaPageTest.test_a_changed_record_shows_nothing` (#76), seen red first on `2711d15`'s code.
      broken: a broken record answered as a page → AssertionError: 200 != 500

## Verify
```bash
python -m unittest discover -s tests
```

## Notes
- **Decided here, not by `plan.md`:** the standard library's server, pages built by Python with no
  script, the port 8765, the check of the `Host` header. That check is what stops a page on the
  internet from reaching this one through the browser by giving its own name this computer's
  address.
- **Known limit:** another person or program on this computer can open the page. It answers this
  computer, not one person.
- Tests start the server on port 0 in a thread, and stop it; none uses a fixed port.
- The test homes hold invented prices' results only. With real ideas the page shows the results
  that must stay on this computer, which is why C07.10 holds.
- `tests/test_no_orders.py` (C03.13) reads `app/page.py` too: it allows no IPv4 address in
  `app/` but `127.0.0.1`, so a `0.0.0.0` in the page's code or comments fails
  `NoOrdersTest.test_no_order_address`.
- `app/__main__.py`'s `main()` is 53 lines against the limit of 60: `serve` goes in through a
  helper, as `try-pass-mark` did (H04.3).
- The page reads the record with `record.read`; a home inside the repository is not refused
  here as `ideas._open` refuses it, because the page writes nothing.
- C07.4 reads the printed line through a pipe: `serve` flushes it before it starts to listen.
- **Assumed:** a browser sends the name typed in its address bar as `Host` (what the check
  relies on), and `http.server` answers 501 to a method with no handler (Python 3.13).
- **Hand-off** H07.1 → Day 8: the charts and the two buttons, on this server.
- **Hand-off** H07.2 → Day 8, its audit (from the plan-auditor at Phase 2's start):
  - the final test's bands are worked out on every day from 2016 and only drawn from
    2024-11-01 (`app/ideas.py`, `run(..., first=FIRST_NEWER)`): C08.1 should check the `lower`
    line's 565 points against `indicators` on all days, cut, and say how the empty first
    points are drawn;
  - `/` takes the state from the last event, so a `stopped` line would hide the verdict and
    change the count line: Day 8 says how `stopped` is shown beside the state;
  - H04.4 (rewording `plan.md`'s "not tried" lines at the stop) belongs in H08.1.
- **Hand-off** H07.3 → Day 8, its audit: what no Day 7 test checks, named in the track PRs
  (#75, #76, #79). A missing card, a card that is not JSON, one with no `kind` or a try with no
  `outcome` raises in the handler, and the connection closes with no answer, on `/` and on an
  idea's page; the spec does not say what the page answers then. A name with `%`-escapes is
  compared undecoded (404). Escaping is checked on an idea's page only, not on `/`. Unchecked
  too: the `Allow: GET` header on a 405, the query string cut from the path, the default port 8765.
- **Hand-off** H07.4 → the maintainer, a lesson for `CLAUDE.md` or `docs/procedure.md` (D07.16):
  a track that changes what an earlier track's break command answers must replay the earlier
  breaks of the Day (`break.py` on `specs/breaks/day-NN.json`) before its PR, not only check that
  their finds still occur. Track C learned it from CI's replay.
- **At the close:** the criteria's tests were run here (`tests/test_page.py`, 14 tests, and
  `tests/test_no_orders.py`, OK); the whole Verify command was left to CI, as `CLAUDE.md`'s
  "Before pushing" says. No departure from a criterion: each of the eleven is met as written.
- **Defect** D07.1 — found: auditor · at: audit · cause: spec · made: Day 07 · catchable: auditor ·
  C07.1's "`--host 0.0.0.0` ends with an error" was already true on `main` (`invalid choice:
  'serve'`), so its test could be green before any code.
- **Defect** D07.2 — found: auditor · at: audit · cause: spec · made: Day 07 · catchable: auditor ·
  same-as: D01.3 ·
  the spec never said what Track A's `/` and `/idea/<name>` answer, so C07.5 and C07.10 could be
  green at Track B's start; Track B, seven criteria and two pages, is split into B and C.
- **Defect** D07.3 — found: auditor · at: audit · cause: spec · made: Day 07 · catchable: auditor ·
  the example `data-field="profit"` and C07.7's "profit" name no field of a try or verdict line
  (`above_holding`), and C07.7 held `luck` as a string where the record holds a number.
- **Defect** D07.4 — found: auditor · at: audit · cause: spec · made: Day 07 · catchable: auditor ·
  C07.6 did not say how a try's `trades` is told from the verdict's, nor how `settings` is
  shown; C07.7's values were ones a page rounding to 2 and 4 places would still show.
- **Defect** D07.5 — found: auditor · at: audit · cause: spec · made: Day 07 · catchable: auditor ·
  unsaid: how the six-idea home is built, the state words on `/`, the order of the checks,
  `Host` with no port, methods other than three, and the reader `NoOrdersTest`.
- **Defect** D07.6 — found: auditor · at: recheck · cause: spec · made: Day 07 · catchable: auditor ·
  the first fix gave `main()` as 55 lines (53), said every other `Host` gets 403 where a method
  with no handler gets 501 first, and left C07.8's `not yet approved` out of "The page, exactly".
- **Defect** D07.7 — found: track-reviewer · at: Track A brief · cause: process · made: Day 07 ·
  catchable: track-reviewer · the brief imported the page with `from app import page`, which on
  `main` raises an `ImportError` naming an absolute path, not `No module named 'app.page'`, and
  its one seen-red regex took `invalid choice` from the other tests, so the server tests' wrong
  red would have passed; the import is `importlib.import_module("app.page")` and each class is
  seen red on its own.
- **Defect** D07.8 — found: track-reviewer · at: Track A brief · cause: process · made: Day 07 ·
  catchable: track-reviewer · the brief let a server that listened with `--host` end
  `test_no_host_option` in an uncaught `TimeoutExpired`, an error naming paths, where a red was
  meant; the test catches it and fails with `serve listened with --host`.
- **Defect** D07.9 — found: track-reviewer · at: Track B brief · cause: process · made: Day 07 ·
  catchable: track-reviewer · the brief kept Track A's one-idea home, whose `try` line has no
  `outcome`, so the list's `ideas._state` would raise `KeyError` and `/` drop the connection;
  the home's `try` gets `outcome="failed"`.
- **Defect** D07.10 — found: track-reviewer · at: Track B brief · cause: process · made: Day 07 ·
  catchable: track-reviewer · the brief removed the find of Track A's break "a home with a
  record said to have no ideas" and left the empty home's page unpinned, whose whole body is
  another break's report; the break is re-recorded on `if not events:` and the page kept byte
  for byte.
- **Defect** D07.11 — found: review · at: Track B diff · cause: process · made: Day 07 ·
  catchable: track-reviewer · the brief put C07.11's two answers in `subTest`s, so the test ran
  on to its restore check and `seen-red.py` reported `Lists differ`, not the spec's `200 != 500`;
  the subTest is gone.
- **Defect** D07.12 — found: track-reviewer · at: Track B diff · cause: process · made: Day 07 ·
  catchable: track-reviewer · the six-idea home was one 119-line function, over the limit of 60,
  and C07.5 compared whole rows, a report `break.py` refuses as `[N chars]`; the events are a
  constant beside two functions and the rows are compared field by field.
- **Defect** D07.13 — found: track-reviewer · at: Track C brief · cause: process · made: Day 07 ·
  catchable: track-reviewer · the brief named a loop variable `l` (ruff E741), put `None` after
  `settings` in the page's rendering (a missing `settings` would show `null`, a missing fingerprint
  raise), read cells with `[ ]` in three tests (a missing part a `KeyError`, not a red), and said
  both that every test asks its page first and that C07.7's asks the record first.
- **Defect** D07.14 — found: track-reviewer · at: Track C diff · cause: implementation · made: Day 07 ·
  catchable: track-reviewer · C07.6's test checked the record's lines in a loop that a home with
  no verdict, try or lock would pass by checking nothing, and no test saw the card's `shares`; the
  test now counts one line of each kind and checks `shares`.
- **Defect** D07.15 — found: break on purpose · at: Track C diff · cause: process · made: Day 07 ·
  catchable: track-reviewer · C07.10's messages named the path (`/idea/calm-dip holds http://`),
  which `break.py` refuses as an absolute path; they name the idea (`calm-dip holds http://`).
- **Defect** D07.16 — found: CI · at: Track C PR · cause: process · made: Day 07 ·
  catchable: track-reviewer · Track A's breaks "the Host check taken out" and "every method
  answered as GET" were recorded when every `/idea/<name>` got 404; with an idea's page they get
  200 there, so their reports became `200 != 403` and `200 != 405`, taken from CI's replay. The
  diff's read checked that Track A's finds still occur, not that their reports still hold.
