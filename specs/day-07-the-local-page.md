# Day 07 — The local page: every idea and every verdict

**Phase:** 2 · **Depends on:** Day 6 · **Expected PRs:** 4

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
| B | | the pages and their numbers: C07.5–C07.11 |

## The page, exactly

`python -m app serve --home <home> [--port 8765]` starts a server of the standard library on
`127.0.0.1` and prints `the page is at http://127.0.0.1:8765/`. The address is not a setting.

- A request is answered only when its `Host` header is `127.0.0.1:<port>`; any other, `localhost`
  too, gets 403 and the text `this page answers this computer only`.
- `/` lists every idea in the order proposed: its name, kind, state, number of tries and, with a
  verdict, the verdict. Above the list, one line counts them:
  `6 ideas: 1 pass, 0 fail, 0 not enough evidence, 1 refused, 4 not yet tested`. "Not yet tested"
  is every idea without a verdict and not refused.
- `/idea/<name>` shows the card (rule, reason, pass mark, strategy, settings, shares), each try
  (number, day, settings, trades, profit above holding, good enough or failed), the lock (day,
  settings, the fingerprint's first 12 digits), and the final test: the verdict, trades, profit
  above holding after costs and with costs doubled, holding's profit, the chance of luck and the
  limit. A refused idea shows its reason.
- Every number is the record's own text, not worked out again. Each stands in an element that names
  it, `<td data-field="profit">793.12</td>`, the names being the record's.
- The pages are built by Python, with no script and nothing fetched from another address. Every
  text from a card or the record is escaped.
- Each request reads the record again; a broken chain (Day 5) gives a page that says
  `record.jsonl: the chain breaks at line 4` and shows no idea.
- Only `GET` is answered: any other method gets 405. An unknown path, or an idea not in the
  record, gets 404.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [ ] C07.1 **new** — The server `serve` starts is bound to `127.0.0.1`: its address reads
      `127.0.0.1`, never `0.0.0.0` or the computer's name; `serve` has no option for the address,
      and `--host 0.0.0.0` ends with an error before anything listens. Red today: there is no
      `app/page.py`.
      Test: `LocalOnlyTest.test_bound_to_this_computer` and `LocalOnlyTest.test_no_host_option`
      Plan: P21 "it cannot be opened from another computer"
- [ ] C07.2 **new** — A request with the `Host` header `192.168.1.20:8765`, `example.com`,
      `localhost:<port>`, or none, gets 403 and `this page answers this computer only`, for `/` and
      for `/idea/<name>`, and no name or number of an idea is in the answer. With
      `127.0.0.1:<port>`, `/` gets 200. Red today: there is no server.
      Test: `LocalOnlyTest.test_other_host_names_are_refused`
      Plan: P21 "it cannot be opened from another computer"
- [ ] C07.3 **new** — `POST`, `PUT` and `DELETE` on `/` and on `/idea/<name>` get 405, and the
      record's bytes are the same after them. `/nothing` and `/idea/not-there` get 404. Red today:
      there is no server.
      Test: `LocalOnlyTest.test_only_get` and `LocalOnlyTest.test_not_found`
      Plan: P20 "One page on this computer"
- [ ] C07.4 **new** — `python -m app serve --home <home> --port 0` prints
      `the page is at http://127.0.0.1:<port>/` with the port it got, and `/` answers there. With a
      home that has no record, `/` says `no ideas yet`. Red today: `app` knows no `serve`.
      Test: `ServeCommandTest.test_prints_the_address` and `ServeCommandTest.test_empty_home`
      Plan: P20 "One page on this computer"
- [ ] C07.5 **new** — For a home with six ideas (one proposed, one approved, one failed after 2
      tries, one refused, one locked, one with the verdict `pass`), `/` lists the six in the order
      proposed, each with its state and number of tries, and the line
      `6 ideas: 1 pass, 0 fail, 0 not enough evidence, 1 refused, 4 not yet tested`. Red today:
      there is no page.
      Test: `ListPageTest.test_every_idea_and_the_count`
      Plan: P20 "ideas, verdicts"; P11 "failures included"
- [ ] C07.6 **new** — `/idea/<name>` of the idea with a verdict holds, each in the element named for
      it: the verdict, the trades, the profit above holding after costs and with costs doubled,
      holding's profit, the chance of luck and the limit; and for each try its number, settings,
      trades and profit. Each text equals the record's value for that name, character for
      character. Red today: there is no page.
      Test: `IdeaPageTest.test_every_number_matches_the_record`
      Plan: P21 "Every number on it matches the record"
- [ ] C07.7 **new** — In a home written by the test, whose `verdict` line holds the profit
      `"123456.78"` and the luck `"0.0123"` in a sound chain, the page shows `123456.78` and
      `0.0123`: the page reads the record and works nothing out again. Red today: there is no page.
      Test: `IdeaPageTest.test_the_page_reads_the_record`
      Plan: P21 "Every number on it matches the record"; P09 "Every number comes from tested code"
- [ ] C07.8 **new** — The pages of the refused idea and of the failed one show the reason and the
      two failed tries; the page of the proposed one shows the card and `not yet approved`. Red
      today: there is no page.
      Test: `IdeaPageTest.test_refused_failed_and_proposed`
      Plan: P11 "Every idea is counted"
- [ ] C07.9 **new** — A card whose `reason` is `<script>alert(1)</script> & more` is shown as that
      text: the answer holds `&lt;script&gt;` and no `<script`. Red today: there is no page.
      Test: `IdeaPageTest.test_text_is_escaped`
      Plan: none — a fault of a page that `plan.md` does not name
- [ ] C07.10 **new** — `/` and the six ideas' pages each answer 200, and none of the seven holds
      `<script`, `http://` or `https://`, or a `src=` or `href=` that leaves `127.0.0.1`: the page
      works with the network off and sends nothing out. Red today: an idea's page gets 404.
      Test: `IdeaPageTest.test_nothing_from_another_address`
      Plan: P12 "stay on this computer"
- [ ] C07.11 **new** — After a number is changed in line 3 of the record, `/` and `/idea/<name>`
      answer 500 with `record.jsonl: the chain breaks at line 4` and no idea's name. After the line
      is put back, the next request shows the ideas again, with no restart. Red today: there is no
      page.
      Test: `IdeaPageTest.test_a_changed_record_shows_nothing`
      Plan: P11 "Every idea is counted"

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
- **Hand-off** H07.1 → Day 8: the charts and the two buttons, on this server.
