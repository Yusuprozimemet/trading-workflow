# Day 05 — The idea workflow: card, approval, tries, lock, one final test

**Phase:** 1 · **Depends on:** Day 4 · **Expected PRs:** 6

## Goal
An idea moves from its card to a verdict by steps the app records and enforces: approved before any
test, tried on older prices only, every try counted, locked with a fingerprint, and tested once on
the newer prices with the limit for luck its turn gives it.

## In scope
- `app/record.py`: `read(home)`, the record's lines as a list of dicts, oldest first (`[]` when
  there is no `record.jsonl`), raising `ValueError` with the chain's line when it breaks; and
  `add(home, idea, event, day, **fields)`, which reads first, appends one line and returns its dict.
- `app/ideas.py`: `propose(home, card_path, today)`, `approve(home, name, today)`,
  `try_older(home, name, prices, today, settings=None)`, `lock(home, name, prices, today, try_number=None)`,
  `final(home, name, prices, today)`, `ideas(home)` and `fingerprint(strategy_path, settings,
  shares, kind)`. `home` and `card_path` are paths, `today` a `datetime.date`, `prices` a Day 1
  `Prices`, `settings` a dict of the settings the try changes. Each of the five steps returns the
  dict of the last line it added; a refusal raises `ValueError` whose text is the refusal's line,
  after adding the `refused` line where the table records one; the text of a refusal that
  recorded `refused` is `<name> was refused: <the reason>`. `ideas` returns one string for each
  idea; `fingerprint` returns 64 hex digits. `app.ideas` calls the check for a future price as
  `uses_the_future(strategy, prices, settings)`, a name of its own module looked up at each call,
  so a test can put a function in its place with `unittest.mock.patch("app.ideas.uses_the_future")`.
- `app/__main__.py`: the command `idea` with six words: `propose`, `approve`, `try`, `lock`,
  `final`, `list`, added through a helper as `_add_try_pass_mark` is (`main()` is 47 lines of 60);
  and `test` and `future` on folders of real prices (C05.19).
- The tests: `tests/test_ideas.py`, every class of this Day's `Test:` lines but `FinalTest`,
  `ListTest` and C05.18's `CommandTest`, which are in `tests/test_final.py` (`tests/test_ideas.py`
  holds 762 of the 800 lines a test file may hold), and C05.19's `CommandTest`, in
  `tests/test_tester.py`; each test importing `app.ideas` or `app.record` inside itself (D04.10); and
  the edit C05.19 makes to `tests/test_tester.py`.

## Out of scope
- The planted ideas and BBRSI's card — Day 6. The page and its buttons — Days 7 and 8.
- Fake money day by day after a pass — Phase 3.
- Who types a command: the app cannot tell. `plan.md`'s rule that the maintainer approves is kept by
  people; the agents of Phase 4 get no `approve`.

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | the card and the record: C05.1–C05.4 |
| B | | tries on older prices and the lock: C05.6–C05.11, C05.20 |
| C | | the final test and the list, with the command `idea` and its word `list`: C05.5, C05.12–C05.17 |
| D | | the five other words of `idea`, and `test` and `future` on real prices: C05.18, C05.19; its PR re-records or retires the in-force breaks of Day 2's C02.13 and Day 3's C03.4 whose find it rewrites or makes occur twice (`specs/README.md`, "A later PR re-records or retires an earlier Day's break"), and changes no closed Day's spec |

## The workflow, exactly

Everything about ideas sits in one **home** folder, given to every command: `record.jsonl`, and for
each idea `ideas/<name>/card.json`, `try-1.json`, `try-2.json` … and `final.json` (the records of
its tests, as Day 2 writes them). For invented prices a home is a temporary folder; for real prices
it is outside the repository: a home inside the repository is refused, with
`<home> is inside the repository: the record of ideas stays outside it`.

**The card** is JSON: `name` (small letters, digits and hyphens), `kind` (`dip`; other kinds come in
Phase 5), `rule` and `reason` in words, `strategy` (the file), `settings`, `shares`. The card's settings are the idea's own: they name
exactly the settings of the strategy file, and a try without others runs with them. A relative
`strategy` path is read from the working directory, and the path as the card writes it is the
`<strategy file>` of every line below. `propose` adds the key `pass_mark`, the text
`good enough with 30 trades or more and a profit above holding after costs on the older prices`,
and stores the card as `json.dumps(card, indent=2, sort_keys=True)` and a `\n`, in UTF-8; the
SHA-256 recorded with `proposed` is that of the stored file's bytes.

**The record** is one line of JSON for each event, added at the end, never rewritten: the keys
`number` (1 for the first line), `idea`, `event`, `day` (`YYYY-MM-DD`) and `prev`, the SHA-256 in
hex of the line before it, its UTF-8 bytes without its `\n` (empty for the first), then the
event's own keys of the table below; each line is `json.dumps(line, sort_keys=True)`.
Every command first reads the whole record and refuses a broken chain, naming the first line whose
`prev` is not the SHA-256 of the line before it: `record.jsonl: the chain breaks at line 4`. The day comes from `--today`, or the computer's
date without it.

| Event | Needs | Records | Refused when |
|---|---|---|---|
| `proposed` | a card | the card's SHA-256 | a field is missing (`the card has no reason`); the name is not small letters, digits and hyphens (`the name BBRSI may hold small letters, digits and hyphens only`); the name is in the record (`bbrsi is already in the record`); the kind is not built (`kind "pairs" is not built yet`); the settings are not the strategy file's (`the card's settings are not the strategy's`); `load` refuses the strategy file (its line) |
| `approved` | proposed | | the name is not in the record (`bbrsi is not in the record`), which `try`, `lock` and `final` refuse too; already approved (`bbrsi is already approved`); the stored card's text is not the one proposed (`the card of bbrsi was changed after it was proposed`), which every later step refuses too |
| `try` | approved | the try's number, its settings, trades, profit above holding, `good enough` or `failed`, its file | not approved (`bbrsi is not approved`); locked (`bbrsi is locked`); a setting the strategy does not have (`bbrsi has no setting rsi_low`); a share of the card the prices lack (`the prices have no S07`) |
| `refused` | | the reason | |
| `locked` | a try that was good enough | that try's settings, the fingerprint | no try (`bbrsi has not been tried`); the try named does not exist (`bbrsi has no try 5`); the try named failed (`try 2 of bbrsi failed: nothing to lock`); locked already (`bbrsi is locked`) |
| `opened` | locked | the limit for luck, how many ideas opened before | see below |
| `verdict` | opened | the verdict and its numbers, its file | |

- **Older prices** are the days up to 2024-10-31, **newer prices** the days from 2024-11-01 to
  2026-12-31; a later day in the folder is left out. A try hands the strategy the older days only.
- **The shares** of a try and of the final test are the card's, in the card's order (every test's
  card carries `S01`–`S20` in that order, except C05.8's `S21` case): the prices of
  any other share are left out, and a share of the card the prices lack is refused before
  anything is recorded.
- **The settings of a try** are the card's, with those the try names put in their place. On the
  command line each is `--settings <name>=<value>`, the value read with `json.loads` (`35` is the
  number 35, `1.5` the number 1.5). A setting the strategy lacks is refused and records nothing:
  it is a typing error, not a try.
- A refusal of the table records nothing, except the two that record `refused`: the check for a
  future price and a changed fingerprint.
- **A try is good enough** with 30 trades or more and a profit above holding after costs; else it
  failed. A failed idea may be tried again, with other settings: each try is counted.
- **The check for a future price** runs before an idea's first try, and again at the lock with the
  settings being locked, both times on the older days only; before the first try it is handed that
  try's settings (the card's, with those the try names in their place). A reason from it is recorded as `refused`, and the idea is refused for
  good: every later command for it answers `bbrsi was refused: <the reason>`.
- **The lock** takes the last try, or the try named. **The fingerprint** is the SHA-256 of the
  strategy file's text with every line ending as `\n`, the locked settings as JSON with sorted
  keys, the shares and the kind.
- **The final test** first works out the fingerprint again. If it differs, the idea is `refused`
  with `changed after it was locked: <strategy file> is not the file that was locked`, and the
  newer prices stay closed. Else it records `opened`, and only then runs: the decisions from
  2024-11-01 on, counted against holding, the chance of luck against the limit, the verdict.
- **The limit for luck** is `limit(n)` of Day 4, `n` the ideas of any kind that have an `opened`
  line in this home already.
- **The list:** `ideas` gives `<name>: <state>, tries: <n>` for each idea, in the order proposed,
  `<n>` its `try` lines. The state is the idea's last step: `proposed`, `approved`, `good enough`
  or `failed` (its last try), `refused: <the reason>`, `locked`, `opened, no verdict`, or the
  verdict (`pass`, `fail`, `not enough evidence`).
- **The commands:** `python -m app idea <word> … --home <home> [--today YYYY-MM-DD]` print one line
  and exit 0 when a step was recorded, or print the refusal's line and exit 1 (also when the
  refusal recorded `refused`). The line of a step is `<name>: <event>, line <number> of the record`,
  `<event>` being `proposed`, `approved`, `try <k> good enough` or `try <k> failed`, `locked`, or
  the verdict for `final`, whose line number is the `verdict` line's. `list` prints the lines of
  `ideas` and exits 0.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [x] C05.1 **new** — `propose` with a full card stores `ideas/<name>/card.json` with the pass mark
      added, and the record's first line is the `proposed` event with number 1, the day given and
      an empty `prev`. Red today: there is no `app/ideas.py`.
      Test: `CardTest.test_propose_stores_the_card`
      Plan: P18 "Idea card"
      Evidence: `CardTest.test_propose_stores_the_card` (#43), seen red first on `ba9e87e`'s code.
      broken: C05.1 the pass mark not added → AssertionError: False is not true : the stored card is not the card with its pass mark
      broken: C05.1 the first line's prev not empty → AssertionError: '0' != ''
      broken: C05.1 the card stored unsorted → AssertionError: False is not true : the stored card is not the card dumped
- [x] C05.2 **new** — `propose` refuses, with the lines given above and no line added to the
      record: a card without `reason`, a name already in the record, the kind `pairs`, a name with
      a capital letter, settings with one of the strategy file's left out, a strategy file that
      imports `os` (the line of Day 2's `load`), and a home inside the repository. Red today: there
      is no `propose`.
      Test: `CardTest.test_propose_refuses`
      Plan: P18 "Idea card"; P12 "the results of real ideas"
      Evidence: `CardTest.test_propose_refuses` (#43), seen red first on `ba9e87e`'s code.
      broken: C05.2 a card without reason → AssertionError: ValueError not raised
      broken: C05.2 capital letters in a name → AssertionError: ValueError not raised
      broken: C05.2 a name that is not text → FAILED (errors=1)
      broken: C05.2 a name proposed twice → AssertionError: ValueError not raised
      broken: C05.2 the kind pairs built → AssertionError: ValueError not raised
      broken: C05.2 settings left out allowed → AssertionError: ValueError not raised
      broken: C05.2 the strategy file not loaded → AssertionError: ValueError not raised
      broken: C05.2 a home inside the repository → AssertionError: 'kind "trend" is not built yet' != '<home> is inside the repository: the record of ideas stays outside it'
- [x] C05.3 **new** — `approve` adds the `approved` event; a second `approve` and an `approve` of a
      name not proposed are refused and add nothing; after one letter of the stored card is
      changed, `approve` is refused with `the card of <name> was changed after it was proposed`.
      Red today: there is no `approve`.
      Test: `ApprovalTest.test_approve_once` and `ApprovalTest.test_a_changed_card`
      Plan: P18 "approval"
      Evidence: `ApprovalTest.test_approve_once` and `ApprovalTest.test_a_changed_card` (#43), seen red first on `ba9e87e`'s code.
      broken: C05.3 approved twice → AssertionError: False is not true : the record changed
      broken: C05.3 a name not proposed approved → AssertionError: 'the card of dip-two was changed after it was proposed' != 'dip-two is not in the record'
      broken: C05.3 a changed card approved → AssertionError: ValueError not raised
      broken: C05.3 a missing card approved → FAILED (errors=1)
- [x] C05.4 **new** — Each line of the record holds the SHA-256 of the line before it. After a
      number is changed in line 3 of a five-line record, `propose` and `approve` answer
      `record.jsonl: the chain breaks at line 4` and add nothing; after line 3 is taken out,
      `record.jsonl: the chain breaks at line 3`. Red today: there is no `app/record.py`.
      Test: `RecordTest.test_chain` and `RecordTest.test_a_changed_line_stops_everything`
      Plan: P11 "Every idea is counted"
      Evidence: `RecordTest.test_chain` and `RecordTest.test_a_changed_line_stops_everything` (#43), seen red first on `ba9e87e`'s code.
      broken: C05.4 the chain not checked → AssertionError: ValueError not raised
      broken: C05.4 prev of the first line → FAILED (errors=1)
      broken: C05.4 add without reading the record → AssertionError: ValueError not raised
- [x] C05.5 **new** — `ideas` gives every idea of the record with its state and its number of
      tries, in the order proposed: for a home with `one` proposed, `two` approved, `three`
      (`tests/strategies/listed.py`) failed after 2 tries, `four` (`planted/tomorrow.py`) refused at
      its first try, `five` (BBRSI) locked after 1 try and `six` (BBRSI) with the verdict `pass`,
      on the `dip` set of seed 5000, the six lines `one: proposed, tries: 0`,
      `two: approved, tries: 0`, `three: failed, tries: 2`, `four: refused: <the reason of Day 3>,
      tries: 0`, `five: locked, tries: 1` and `six: pass, tries: 1`, in that order.
      `python -m app idea list --home <home>` prints them. Red today: there is no `ideas`.
      Test: `ListTest.test_every_idea_is_listed`
      Plan: P11 "failures included"; P01 "gets a verdict, and is recorded"
      Evidence: `ListTest.test_every_idea_is_listed` (#49), seen red first on `ef61141`'s code.
      broken: C05.5 no tries counted → AssertionError: False is not true : the list is not the six ideas
      broken: C05.5 the ideas sorted by name → AssertionError: False is not true : the list is not the six ideas
      broken: C05.5 a try's outcome not given → AssertionError: False is not true : the list is not the six ideas
      broken: C05.5 a refusal without its reason → AssertionError: False is not true : the list is not the six ideas
      broken: C05.5 idea list exits 0 on a refusal → AssertionError: False is not true : a home in the repository was not refused
- [x] C05.6 **new** — `try_older` hands the strategy 2,304 days of an invented set and no more: a
      strategy written in the test that decides to buy on every day when it is handed more than
      2,304 days makes no trade, and the try's record file holds no day after 2024-10-31. The
      check for a future price gets the same 2,304 days: the test puts a function of its own in
      the check's place and reads what it was handed. Red today: there is no `try_older`.
      Test: `TryTest.test_only_older_prices`
      Plan: P42 "The newer prices open only for a locked idea"
      Evidence: `TryTest.test_only_older_prices` (#46), seen red first on `bf8ca48`'s code.
      broken: C05.6 a try handed every day → AssertionError: False is not true : the check was not handed 2304 days
      broken: C05.6 the check handed every day → AssertionError: False is not true : the check was not handed 2304 days
- [x] C05.7 **new** — BBRSI on the invented `dip` set of seed 5000 is `good enough` on its first
      try; `tests/strategies/listed.py` with three trades `failed`. Three tries of one idea are
      numbered 1, 2 and 3, each with its settings, its trades and its profit above holding in the
      record and its file beside the card. Red today: there is no `try_older`.
      Test: `TryTest.test_good_enough_and_failed` and `TryTest.test_every_try_is_counted`
      Plan: P43 "Every try is counted"; P18 "count of tries"
      Evidence: `TryTest.test_good_enough_and_failed` and `TryTest.test_every_try_is_counted` (#46), seen red first on `bf8ca48`'s code.
      broken: C05.7 good enough above 30 trades only → AssertionError: 'failed' != 'good enough'
      broken: C05.7 good enough without a profit → AssertionError: 'good enough' != 'failed'
      broken: C05.7 every try numbered 1 → AssertionError: False is not true : a number
- [x] C05.8 **new** — A try with `rsi_buy=35` runs with that setting and the card's other
      settings; a try with `rsi_low=35` is refused with `<name> has no setting rsi_low` and adds no
      line, so the idea is not refused and the next try is try 2. A try on a card whose shares
      include `S21`, which the set lacks, is refused with `the prices have no S21` and adds no line. `try_older` on an idea not approved is refused with `<name> is not approved`, and
      after the stored card's text was edited with
      `the card of <name> was changed after it was proposed`. Red today: there is no `try_older`.
      Test: `TryTest.test_settings_of_a_try`, `TryTest.test_no_try_before_approval` and
      `TryTest.test_a_changed_card`
      Plan: P43 "Every try is counted"; P18 "approval"
      Evidence: `TryTest.test_settings_of_a_try`, `TryTest.test_no_try_before_approval` and `TryTest.test_a_changed_card` (#46), seen red first on `bf8ca48`'s code.
      broken: C05.8 the try's settings ignored → AssertionError: False is not true : the try did not run with its setting
      broken: C05.8 an unknown setting tried → AssertionError: ValueError not raised
      broken: C05.8 a missing share tried → AssertionError: "'S21' is not in list" != 'the prices have no S21'
      broken: C05.8 a try before approval → AssertionError: ValueError not raised
      broken: C05.8 a try of a changed card → AssertionError: ValueError not raised
      broken: C05.8 the folder's order of shares → AssertionError: '97.79' != '97.39'
- [x] C05.9 **new** — The first try of an idea whose strategy is `planted/tomorrow.py` records
      `refused` with the reason of Day 3 and runs no test: the record has no `try` line. A later
      `try_older` or `lock` for it answers `<name> was refused: ` and the reason, and adds
      nothing (`final`'s half is C05.13's, in Track C). Red today: there is no `try_older`.
      Test: `TryTest.test_a_cheat_is_refused_for_good`
      Plan: P44 "the planted cheating idea must be refused"
      Evidence: `TryTest.test_a_cheat_is_refused_for_good` (#46), seen red first on `bf8ca48`'s code.
      broken: C05.9 a refused idea tried again → AssertionError: False is not true : the record changed
      broken: C05.9 no check at the first try → AssertionError: ValueError not raised
      broken: C05.9 the first try's reason not recorded → AssertionError: ValueError not raised
- [x] C05.10 **new** — `lock` after a good-enough try records `locked` with that try's settings and
      a fingerprint of 64 hex digits; `lock` with try 1 named, after a failed try 2, locks try 1's
      settings. `lock` with no try, `lock` of a failed try, `lock` of try 5 when there are two, and
      `lock` after the stored card's text was edited, are refused with the lines of the table and
      add nothing. `try_older` on a locked idea is refused with `<name> is locked`. Red today:
      there is no `lock`.
      Test: `LockTest.test_lock_stores_settings_and_fingerprint` and `LockTest.test_lock_refuses`
      Plan: P18 "lock"; P30 "A locked idea is stored with a fingerprint of its text and settings"
      Evidence: `LockTest.test_lock_stores_settings_and_fingerprint` and `LockTest.test_lock_refuses` (#46), seen red first on `bf8ca48`'s code.
      broken: C05.10 the lock takes the first try → AssertionError: ValueError not raised
      broken: C05.10 a missing try locked → AssertionError: ValueError not raised
      broken: C05.10 a failed try locked → AssertionError: ValueError not raised
      broken: C05.10 a lock with no try → FAILED (errors=1)
      broken: C05.10 locked twice → AssertionError: ValueError not raised
      broken: C05.10 a try after the lock → AssertionError: ValueError not raised
      broken: C05.10 a changed card locked → AssertionError: ValueError not raised
- [x] C05.11 **new** — The fingerprint of a strategy file whose lines end in `\r\n` equals that of
      the same file with `\n`; it differs when one digit of the file changes, when one locked
      setting changes, and when one share is taken off the card. Red today: there is no
      fingerprint.
      Test: `LockTest.test_fingerprint`
      Plan: P30 "if the fingerprint differs, it is refused"
      Evidence: `LockTest.test_fingerprint` (#46), seen red first on `bf8ca48`'s code.
      broken: C05.11 line endings kept → AssertionError: False is not true : the crlf file has another fingerprint
      broken: C05.11 the kind left out → AssertionError: False is not true : another kind kept the fingerprint
- [x] C05.12 **new** — `final` on BBRSI locked on the `dip` set of seed 5000 records `opened` and
      then `verdict`, with the verdict `pass` and its numbers: the trades, the profit above holding
      after costs and with costs doubled, holding's profit, the chance of luck and the limit
      `0.05`; `final.json` holds no day before 2024-11-01. Each number equals what Day 2's `run`
      with `first` 2024-11-01 and Day 4's functions give for the same strategy and prices. Red
      today: there is no `final`.
      Test: `FinalTest.test_a_final_test_and_its_numbers`
      Plan: P18 "final test, verdict"; P01 "is tested honestly, gets a verdict"
      Evidence: `FinalTest.test_a_final_test_and_its_numbers` (#49), seen red first on `ef61141`'s code.
      broken: C05.12 final.json from the first day → AssertionError: False is not true : trades differ
      broken: C05.12 the chance of luck not recorded → AssertionError: False is not true : luck differs
      broken: C05.12 holding's profit as the idea's → AssertionError: False is not true : holding differs
      broken: C05.12 the verdict on the first limit → AssertionError: False is not true : the third verdict did not use its limit
      broken: C05.12 the card's settings run → AssertionError: False is not true : trades differ
      broken: C05.12 a day after 2026-12-31 kept → AssertionError: False is not true : the verdict is not pass
- [x] C05.13 **new** — A second `final` for the same idea is refused with
      `<name> opened the newer prices on <day>: they open once`, and adds nothing. `final` on an
      idea that is not locked is refused with `<name> is not locked`; on a locked idea whose stored
      card's text was then edited, with `the card of <name> was changed after it was proposed`;
      on an idea refused by the check for a future price (C05.9), with `<name> was refused: ` and
      the reason; each adds nothing. Red today: there is no `final`.
      Test: `FinalTest.test_the_newer_prices_open_once` and `FinalTest.test_final_needs_a_lock`
      Plan: P31 "opened once for each locked idea"; P42 "once"
      Evidence: `FinalTest.test_the_newer_prices_open_once` and `FinalTest.test_final_needs_a_lock` (#49), seen red first on `ef61141`'s code.
      broken: C05.13 opened twice → AssertionError: ValueError not raised
      broken: C05.13 final without a lock → FAILED (errors=1)
      broken: C05.13 a changed card opened → AssertionError: ValueError not raised
      broken: C05.13 a refused idea not named so → AssertionError: False is not true : the message differs
- [x] C05.14 **new** — When one digit of the strategy file is changed after the lock, `final`
      records `refused` with
      `changed after it was locked: <strategy file> is not the file that was locked`; the record
      has no `opened` line for the idea, and the idea does not count for the next idea's limit.
      Red today: there is no `final`.
      Test: `FinalTest.test_changed_after_the_lock`
      Plan: P06 "Refused, with the reason"; P30 "if the fingerprint differs, it is refused"
      Evidence: `FinalTest.test_changed_after_the_lock` (#49), seen red first on `ef61141`'s code.
      broken: C05.14 the fingerprint not checked → AssertionError: ValueError not raised
      broken: C05.14 the card's settings fingerprinted → FAILED (errors=1)
- [x] C05.15 **new** — In one home, the first idea's `opened` line holds the limit `0.05`, the
      second idea's `0.025` and the third's `0.0125`, whatever verdicts the earlier ones got.
      Red today: there is no `final`.
      Test: `FinalTest.test_the_limit_halves_with_each_idea`
      Plan: P38 "the limit for luck gets stricter with each one, whatever its kind"; P43 "the limit for luck gets stricter"
      Evidence: `FinalTest.test_the_limit_halves_with_each_idea` (#49), seen red first on `ef61141`'s code.
      broken: C05.15 only passes counted → AssertionError: False is not true : the limits do not halve
      broken: C05.15 only this idea counted → AssertionError: False is not true : the limits do not halve
- [x] C05.16 **new** — When the strategy raises an error during the final test, the record ends with
      the idea's `opened` line and no `verdict`; `ideas` gives it as `opened, no verdict`; a second
      `final` is refused as in C05.13; and the idea counts for the next idea's limit. Red today:
      there is no `final`.
      Test: `FinalTest.test_a_final_test_that_breaks_stays_opened`
      Plan: P42 "The newer prices open only for a locked idea, once"
      Evidence: `FinalTest.test_a_final_test_that_breaks_stays_opened` (#49), seen red first on `ef61141`'s code.
      broken: C05.16 only verdicts counted → AssertionError: False is not true : the limit is not 0.025
      broken: C05.16 opened listed as opened → AssertionError: False is not true : broke is not listed
- [x] C05.17 **new** — `final` on prices that end before 2026-12-31 is refused with
      `the newer prices end on <day>: they are not complete`, and records nothing. Red today: there
      is no `final`.
      Test: `FinalTest.test_newer_prices_not_complete`
      Plan: P31 "so the download comes after that day"
      Evidence: `FinalTest.test_newer_prices_not_complete` (#49), seen red first on `ef61141`'s code.
      broken: C05.17 incomplete prices opened → AssertionError: ValueError not raised
      broken: C05.17 a missing share skipped → AssertionError: ValueError not raised
      broken: C05.17 prices of no day → FAILED (errors=1)
- [x] C05.18 **new** — `python -m app idea propose <card file> --home <home>`, then `approve`,
      `try`, `lock` and `final`, each as `python -m app idea <word> <name> --home <home>`, with
      `--prices <folder>` for `try`, `lock` and `final`, `--settings rsi_buy=35` for `try` and `--try 1`
      for `lock`, on BBRSI's card and the saved `dip` set of seed 5000: they print
      `bbrsi: proposed, line 1 of the record`, `bbrsi: approved, line 2 of the record`,
      `bbrsi: try 1 good enough, line 3 of the record`, `bbrsi: locked, line 4 of the record` and
      `bbrsi: pass, line 6 of the record`, each exiting 0; a second `final` prints C05.13's line
      and exits 1; with `--today 2027-01-04` the event's day is 2027-01-04. With a number changed in line 3
      of the record, each of the six words answers `record.jsonl: the chain breaks at line 4`.
      Red today: `app` knows no `idea`.
      Test: `CommandTest.test_idea_from_card_to_verdict` and
      `CommandTest.test_a_changed_record_stops_every_word`
      Plan: P01 "An idea goes in"
      Evidence: `CommandTest.test_idea_from_card_to_verdict` and `CommandTest.test_a_changed_record_stops_every_word` (#52), seen red first on `dc11255`'s code.
      broken: C05.18 the wrong line number printed → AssertionError: False is not true : propose printed another line
      broken: C05.18 the verdict not printed → AssertionError: False is not true : final printed another line
      broken: C05.18 the try named not passed to lock → AssertionError: False is not true : lock did not take the try named
      broken: C05.18 a fixed day without --today → AssertionError: False is not true : a step without --today is not today
      broken: C05.18 a setting read as a number, not JSON → AssertionError: False is not true : the setting was not read as JSON
      broken: C05.18 list past a broken chain → AssertionError: False is not true : list did not exit 1
- [x] C05.19 **new** — `python -m app test` and `python -m app future` on a folder of prices with no
      `invented.txt` use the days up to 2024-10-31 only, and `test` prints
      `the newer prices stay closed: they open for a locked idea, once` after its line (not after
      a refusal, whose output stays one line); on a folder with `invented.txt` they use every day,
      as on Days 2 and 3. The test saves the `dip` set of seed 5000 and deletes its `invented.txt`;
      its strategy, written in the test, reads the next day's close only when it is handed more
      than 2,304 days, so `future` prints `no future price used` on that folder and the reason of
      Day 3 on the same folder with `invented.txt`. `CommandTest.test_test_prints_and_writes` of
      `tests/test_tester.py`, whose eight days have no `invented.txt`, expects the new line after
      `3 trades, profit 39.42 after costs of 6.05` in both of its runs; its refusal tests are
      unchanged. The rest of C02.13 stays as it was: `test` writes its record only with `--out`,
      and a refused strategy file or folder prints its one line and exits 1, with no traceback
      (`CommandTest.test_test_refused_file` and `test_test_refused_prices`, still green). Red today: both use every day of any folder.
      Replaces: C02.13 — was: `test` prints one line, `3 trades, profit 39.42 after costs of 6.05`, on any folder
      Test: `CommandTest.test_newer_prices_stay_closed_outside_the_workflow` and
      `CommandTest.test_test_prints_and_writes`
      Plan: P42 "The newer prices open only for a locked idea, once"
      Evidence: `CommandTest.test_newer_prices_stay_closed_outside_the_workflow` and `CommandTest.test_test_prints_and_writes` (#52); the new test seen red first on `dc11255`'s code, the edited one expects the new line.
      broken: C05.19 every folder cut → AssertionError: False is not true : test did not use every day of an invented set
      broken: C05.19 no folder cut → AssertionError: False is not true : test did not keep the newer prices closed
      broken: C05.19 future handed every day → AssertionError: False is not true : future was handed the newer prices
      broken: C05.19 the closed line not printed → AssertionError: False is not true : test printed another output
- [x] C05.20 **new** — The check for a future price is handed the settings it checks: with a
      function of the test's in place of `app.ideas.uses_the_future` that records what it is
      handed and returns `None`, BBRSI's first try is checked once with the card's settings, a
      second try with `rsi_buy=35` is not checked, and `lock` of try 2 checks once with try 2's
      settings (`rsi_buy` 35), each time on the 2,304 older days. When the function returns a
      reason at the lock, `lock` records `refused` with that reason and no `locked` line. Red
      today: there is no `lock`.
      Test: `LockTest.test_the_check_at_the_lock`
      Plan: P44 "the planted cheating idea must be refused"; P42 "The newer prices open only for a locked idea"
      Evidence: `LockTest.test_the_check_at_the_lock` (#46), seen red first on `bf8ca48`'s code.
      broken: C05.20 the card's settings checked at the lock → AssertionError: False is not true : the lock's check got other settings
      broken: C05.20 the lock's reason ignored → AssertionError: ValueError not raised

## Verify
```bash
python -m unittest discover -s tests
```

## Notes
- **Decided here, not by `plan.md`:** the home folder and its files; the record as a chain of
  lines; that a card cannot be edited once it is proposed (propose it again under another name);
  that a broken final test still counts as opened; that the check for a future price runs at the
  first try and at the lock, not at every try.
- **Known limit:** the chain shows a line changed or taken out in the middle. It cannot show that
  the last line was changed, that the last lines were cut off, or that the whole file was written
  again.
- **Known limit:** `test --out` of Day 2 writes the record of one test wherever it is told, the
  repository included. The results of real ideas are kept out of it by the home, not by that command. The record of real ideas
  is the maintainer's own file.
- **Known limit:** between two tries nothing stops an edit of the strategy file. That is tuning on
  older prices, which `plan.md` allows and counts; the lock is where it ends.
- Day 6 leans on `lock` with a try named (the tuned idea locks the best of 27 tries) and on
  C05.14's "no `opened` line".
- Day 8 adds one event, `stopped`.
- **Known limit:** `test` and `future` read every day of a folder that holds an `invented.txt`, so
  that file put into a folder of real prices opens the newer prices outside the workflow. The
  workflow's own `try` and `final` cut the days whatever the folder holds.
- **Known limit:** C05.15 serves P38's "whatever its kind" only in its halving: every idea of
  this Day is `dip`, so code that counted `dip` ideas only would pass. The other kinds, and the
  check of it, come in Phase 5.
- **Assumed:** none. The day comes from Python's own date, and the rule for a home inside the
  repository is `_inside` of Day 3 (`app/download.py`); nothing outside the repository is relied on.
- H04.1 (Day 4) is picked up by C05.19's `Replaces: C02.13` line and its edit of
  `CommandTest.test_test_prints_and_writes`. H04.2 (Day 4) is picked up by "The shares" above and
  C05.8's `S21` case; which shares Day 6's planted cards carry stays with Day 6's spec-auditor.
  D03.20 (Day 3, "no test passed `settings`, as Day 5 will") is picked up by C05.20.
- **Defect** D05.1 — found: auditor · at: audit · cause: spec · made: Day 05 · catchable: auditor ·
  C05.19 changed `test`'s output, which `CommandTest.test_test_prints_and_writes` compares whole,
  with no `Replaces:` line and no edited test named (H04.1, dropped); both are named now.
- **Defect** D05.2 — found: auditor · at: audit · cause: spec · made: Day 05 · catchable: auditor ·
  C05.9's test, in Track B, checked `final`, which Track C builds; that half moved to C05.13.
- **Defect** D05.3 — found: auditor · at: audit · cause: spec · made: Day 05 · catchable: auditor ·
  the refusals of a name with a capital letter and of a name not in the record had no line; the
  table gives both now.
- **Defect** D05.4 — found: auditor · at: audit · cause: spec · made: Day 05 · catchable: auditor ·
  `ideas`' lines and the commands' lines and exit codes were given for two states and no word;
  "The list" and "The commands" give them, and C05.5 and C05.18 spell them out.
- **Defect** D05.5 — found: auditor · at: audit · cause: spec · made: Day 05 · catchable: auditor ·
  In scope named no signature, no `fingerprint`, no record keys, no hashing rule, no pass-mark key
  and no seam for C05.6's stand-in check; each is named now.
- **Defect** D05.6 — found: auditor · at: audit · cause: spec · made: Day 05 · catchable: auditor ·
  no criterion checked the check for a future price at the lock with the locked settings (D03.20's
  hand-off); C05.20 does.
- **Defect** D05.7 — found: auditor · at: audit · cause: spec · made: Day 05 · catchable: auditor ·
  the card's shares in a try and the final test, and a folder lacking one, were unsaid (H04.2);
  "The shares" and C05.8's `S21` case say them.
- **Defect** D05.8 — found: auditor · at: audit · cause: spec · made: Day 05 · catchable: auditor ·
  `lock` and `final` after a card edit, `lock` of a try that does not exist, the type of a try's
  setting, whether a refused setting records anything, and where a card's strategy path is read
  from were unsaid; each is said now.
- **Defect** D05.9 — found: auditor · at: audit · cause: spec · made: Day 05 · catchable: auditor ·
  Track C held nine criteria, where tracks of one to four had measured 173 to 446 changed lines;
  the commands and C05.19 are Track D now, and the Day expects 6 PRs.
- **Defect** D05.10 — found: auditor · at: audit · cause: spec · made: Day 05 · catchable: auditor ·
  C05.19's `future` half was red only with a strategy that reads the future after 2024-10-31 only,
  which no line named; it is named now.
- **Defect** D05.11 — found: auditor · at: audit · cause: spec · made: Day 05 · catchable: auditor ·
  found on the recheck: `lock` was given no prices for its check for a future price; C05.5 ran
  `idea list`, which no track built before Track D; Track D's rewrite of `_test` and `_future` left
  Day 2's and Day 3's breaks there unowned; the test cards' shares, which decide `pass`, were
  unsaid; `Replaces: C02.13` would retire C02.13's refusals unstated; the settings of the first
  try's check and the text of a recorded refusal were unsaid. Each is said now.
- **Defect** D05.12 — found: spec-change PR · at: spec-change PR · cause: process · made: Day 05 ·
  catchable: self · the spec change added C05.20 but left the index of Days in `specs/README.md` at
  19 criteria for Day 5, where Day 1's and Day 3's spec changes updated theirs; the PR's reviewer found it,
  and the index says 20 now.
- **Defect** D05.13 — found: track-reviewer · at: Track A brief · cause: process · made: Day 05 ·
  catchable: track-reviewer · the brief compared whole dicts and long bytes with `assertEqual`,
  whose failure text holds `[N chars]`, which `break.py` refuses; they are compared with fixed words now.
- **Defect** D05.14 — found: track-reviewer · at: Track A brief · cause: process · made: Day 05 ·
  catchable: track-reviewer · the brief left open what `subTest` gets, and a home inside the
  repository as a parameter would put an absolute path in every failure's header; `case=<number>` only now.
- **Defect** D05.15 — found: track-reviewer · at: Track A brief · cause: process · made: Day 05 ·
  catchable: track-reviewer · C05.2's and C05.3's tests are red on `main` by the missing
  `app/ideas.py`, not by the missing `propose` and `approve` their Red today gives; the brief did
  not say so, and the PR does now.
- **Defect** D05.16 — found: track-reviewer · at: Track A diff · cause: process · made: Day 05 ·
  catchable: track-reviewer · the PR draft ticked "under 400 changed lines" on a diff of 453; the PR
  carries an `Oversized:` line now.
- **Defect** D05.17 — found: track-reviewer · at: Track A diff · cause: implementation · made: Day 05 ·
  catchable: track-reviewer · `propose` checked `str(name)`, so a card named `5` passed the name
  check and raised `TypeError`; a name that is not text is refused with the name's line, and tested.
- **Defect** D05.18 — found: track-reviewer · at: Track A diff · cause: process · made: Day 05 ·
  catchable: track-reviewer · the PR draft said `propose` checks in the table's order, where `load`
  runs before the check of the settings, which needs the loaded strategy; it says so now.
- **Defect** D05.19 — found: track-reviewer · at: Track A diff · cause: implementation · made: Day 05 ·
  catchable: track-reviewer · no test reached a missing card file nor `record.add` on a broken
  chain, and one list was compared with `assertEqual` against the brief; both are tested, and the
  list compared with fixed words, now.
- **Defect** D05.20 — found: track-reviewer · at: Track B brief · cause: process · made: Day 05 ·
  catchable: track-reviewer · the brief's seen-red step took `seen-red.py`'s exit 0 alone, which one
  matching failure gives; it asks for 11 failures and no error on `main` now.
- **Defect** D05.21 — found: track-reviewer · at: Track B brief · cause: process · made: Day 05 ·
  catchable: track-reviewer · the brief checked C05.8's `rsi_low` on a second idea whose next try
  was try 1, where the spec has the next try of one idea be try 2; it is one idea now.
- **Defect** D05.22 — found: track-reviewer · at: Track B brief · cause: process · made: Day 05 ·
  catchable: track-reviewer · the brief looped over `settings` with no word for `None`, a
  `TypeError`; it says `settings or {}` now.
- **Defect** D05.23 — found: track-reviewer · at: Track B brief · cause: process · made: Day 05 ·
  catchable: track-reviewer · a try and a lock read the card, and a lock the strategy file, twice
  in one call; an edit between the two reads is not guarded. Accepted, and said in the PR.
- **Defect** D05.24 — found: track-reviewer · at: Track B diff · cause: process · made: Day 05 ·
  catchable: track-reviewer · Track A's break "C05.2 the strategy file not loaded" had a find the
  new code repeats three times; it is re-recorded with a find that occurs once.
- **Defect** D05.25 — found: track-reviewer · at: Track B diff · cause: implementation · made: Day 05 ·
  catchable: track-reviewer · no test locked an idea of two tries without naming one, so a lock of
  the first try passed, and none checked that `pick`'s try 2 failed; one does now.
- **Defect** D05.26 — found: track-reviewer · at: Track B diff · cause: implementation · made: Day 05 ·
  catchable: track-reviewer · no try had exactly 30 trades, nor 30 with no profit above holding, so
  `> 30` or a pass mark without the profit passed; two tries of 30 trades test both now.
- **Defect** D05.27 — found: track-reviewer · at: Track B diff · cause: implementation · made: Day 05 ·
  catchable: track-reviewer · every card held S01–S20 in the folder's order, so dropping the card's
  order passed; a card with its shares reversed is tried now.
- **Defect** D05.28 — found: break on purpose · at: Track B diff · cause: implementation · made: Day 05 ·
  catchable: track-reviewer · the reversed card's test read only the trade's share name, which the
  card gives whatever columns are read, so the break of the columns passed; it reads S20's price now.
- **Defect** D05.29 — found: track-reviewer · at: Track B diff · cause: implementation · made: Day 05 ·
  catchable: track-reviewer · no test changed the kind given to `fingerprint`, which the spec's
  fingerprint holds; `LockTest.test_fingerprint` does now, and C05.11 does not ask it.
- **Departure** (Track C): FinalTest and ListTest are in `tests/test_final.py`, where In scope put
  every class in `tests/test_ideas.py`: that file holds 762 lines, and a test file may hold 800.
  In scope names `tests/test_final.py` now, changed in Track C's PR after its reviewer found the
  move outside In scope (D05.38); the spec-auditor's recheck found that Track D's C05.18
  `CommandTest` would not fit either, and In scope puts it in `tests/test_final.py` too.
- **Departure** (Track C): `final` refuses incomplete prices and a share the prices lack before it works
  out the fingerprint again, where "The final test" has the fingerprint first: a refusal that records
  nothing comes before the one that records `refused`. Incomplete prices with a changed file answer
  `not complete`, and the next `final` on complete prices records `refused`.
- **Known limit** (Track C): `final` reads the strategy file twice, in `fingerprint` and in `load` after
  `opened`; an edit between the two reads, inside one call, is not guarded (as D05.23 for the lock).
- **Defect** D05.30 — found: track-reviewer · at: Track C brief · cause: process · made: Day 05 ·
  catchable: track-reviewer · the brief's `_cut` removed the find of Track B's break "C05.6 a try
  handed every day" and did not say so; it is re-recorded on `_older`'s one line now.
- **Defect** D05.31 — found: track-reviewer · at: Track C brief · cause: process · made: Day 05 ·
  catchable: track-reviewer · the brief moved the tests to a new file without recording it as a
  departure, imported a name no test used, and gave `three` the card's settings for "3 trades"
  (1 trade); each is fixed.
- **Defect** D05.32 — found: track-reviewer · at: Track C brief · cause: process · made: Day 05 ·
  catchable: track-reviewer · no test reached `idea list`'s exit 1; ListTest refuses a home inside
  the repository now.
- **Defect** D05.33 — found: break on purpose · at: Track C diff · cause: implementation · made: Day 05 ·
  catchable: track-reviewer · C05.15's test read the limits only, so a verdict worked out on the
  first limit passed; the third idea's verdict is asserted now.
- **Defect** D05.34 — found: track-reviewer · at: Track C diff · cause: implementation · made: Day 05 ·
  catchable: track-reviewer · every final test locked the card's own settings, so a final test or a
  fingerprint on the card's settings passed; C05.12's test locks try 2, with `rsi_buy` 35.
- **Defect** D05.35 — found: track-reviewer · at: Track C diff · cause: implementation · made: Day 05 ·
  catchable: track-reviewer · no test handed `final` a day after 2026-12-31, prices of no day or
  prices lacking a share of the card; each is tested now.
- **Defect** D05.36 — found: track-reviewer · at: Track C diff · cause: process · made: Day 05 ·
  catchable: self · the PR's draft ticked "under 400 changed lines" with no `Oversized:` line;
  it has one now.
- **Defect** D05.37 — found: review · at: Track C diff · cause: process · made: Day 05 ·
  catchable: self · `break.py --record` wrote the interpreter's absolute path into the 25 manifest
  commands of Track C's breaks; they say `python` now, as the earlier entries do.
- **Defect** D05.38 — found: driver reviewer · at: Track C PR · cause: process · made: Day 05 ·
  catchable: self · Track C moved FinalTest and ListTest into `tests/test_final.py` and recorded it
  only as a Departure in the Notes, leaving In scope naming `tests/test_ideas.py`: work outside In
  scope. The PR's reviewer found it; In scope names the new file now, rechecked by the spec-auditor.
- **Defect** D05.39 — found: driver reviewer · at: Track C PR · cause: process · made: Day 05 ·
  catchable: self · the PR's `Oversized:` line counted the code's added lines only (124), where its
  other parts counted added and removed lines; the code is 129 changed lines, and the parts add to
  the total now.
- **Departure** (Track D): C05.18's Red today says `app` knows no `idea`; Track C built `idea list`,
  so on `main` its tests stop at `app knows no idea propose`, the same missing command one word on.
- **Known limit** (Track D): a strategy that raises inside `idea final` ends the command in a
  traceback, and the record keeps its `opened` line (C05.16); no criterion asks for one line there.
  A folder without `invented.txt` whose days all fall after 2024-10-31 is cut to no days, untested.
- **Defect** D05.40 — found: track-reviewer · at: Track D brief · cause: process · made: Day 05 ·
  catchable: track-reviewer · the brief had `_idea_lines` return one string, which `_idea` prints a
  character a line; it returns a list now.
- **Defect** D05.41 — found: track-reviewer · at: Track D brief · cause: spec · made: Day 05 ·
  catchable: auditor · C05.18's Red today predates Track C's `idea list`, and the brief's seen-red
  differed from it unsaid; the Departure above says so.
- **Defect** D05.42 — found: track-reviewer · at: Track D brief · cause: process · made: Day 05 ·
  catchable: track-reviewer · the brief kept `assertEqual` on `test`'s two-line output, whose failure
  prints `[N chars]`, which `break.py` refuses; it is compared with `assertTrue` now.
- **Defect** D05.43 — found: track-reviewer · at: Track D diff · cause: process · made: Day 05 ·
  catchable: self · the PR draft said C02.13's breaks go unchecked as C05.19 replaces it, where a
  `Replaces:` counts only once ticked, and that the Notes held the departure before they did; the
  break "C02.13 the line gives the profit with costs doubled", whose report the edited test
  changes, is retired at `main`, as re-recording it would change Day 2's spec.
- **Defect** D05.44 — found: track-reviewer · at: Track D diff · cause: process · made: Day 05 ·
  catchable: self · the PR draft said every word reads the record before the prices; `try`, `lock`
  and `final` load the folder first, so a bad folder answers before a broken chain. The PR says so.
- **Defect** D05.45 — found: track-reviewer · at: Track D diff · cause: implementation · made: Day 05 ·
  catchable: track-reviewer · no test reached `lock --try` with another try after it, nor a word
  without `--today`; `test_a_changed_record_stops_every_word` does both now.
- **Defect** D05.46 — found: break on purpose · at: Track D diff · cause: process · made: Day 05 ·
  catchable: self · two breaks failed elsewhere than they named (a strategy's error, and a setup
  step before the chain was broken); they were replaced by breaks reaching their own assertions.
- **Close:** 20 of 20 criteria ticked, each seen red on the code before its track and broken on
  purpose at least once: 77 breaks, every one recorded by `break.py --record` in its track's PR
  (`specs/breaks/day-05.json`); `break-lines.py --spec` finds 77 of 77 `broken:` lines agreeing.
  C05.19's edited `CommandTest.test_test_prints_and_writes` was red by the new line it expects;
  only the new test of C05.19 has a `seen red:` line in #52. The Day 2 break of C02.13 that Track D
  retired at `main` (D05.43) stays in `specs/breaks/day-02.json`, pinned; Day 2's spec is unchanged.
- **Cost** (close): Day 5 has no row on the `dashboard-data` branch:
  `publish-counts.py` found no session of this project on this machine, as at Day 4's close.
