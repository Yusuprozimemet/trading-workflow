# Day 05 — The idea workflow: card, approval, tries, lock, one final test

**Phase:** 1 · **Depends on:** Day 4 · **Expected PRs:** 5

## Goal
An idea moves from its card to a verdict by steps the app records and enforces: approved before any
test, tried on older prices only, every try counted, locked with a fingerprint, and tested once on
the newer prices with the limit for luck its turn gives it.

## In scope
- `app/ideas.py`: `propose`, `approve`, `try_older`, `lock`, `final`, `ideas`. `app/record.py`: the
  record. `app/__main__.py`: the command `idea` with six words: `propose`, `approve`, `try`, `lock`,
  `final`, `list`.

## Out of scope
- The planted ideas and BBRSI's card — Day 6. The page and its buttons — Days 7 and 8.
- Fake money day by day after a pass — Phase 3.
- Who types a command: the app cannot tell. `plan.md`'s rule that the maintainer approves is kept by
  people; the agents of Phase 4 get no `approve`.

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | the card and the record: C05.1–C05.4 |
| B | | tries on older prices and the lock: C05.6–C05.11 |
| C | | the final test, the list and the commands: C05.5, C05.12–C05.19 |

## The workflow, exactly

Everything about ideas sits in one **home** folder, given to every command: `record.jsonl`, and for
each idea `ideas/<name>/card.json`, `try-1.json`, `try-2.json` … and `final.json` (the records of
its tests, as Day 2 writes them). For invented prices a home is a temporary folder; for real prices
it is outside the repository: a home inside the repository is refused, with
`<home> is inside the repository: the record of ideas stays outside it`.

**The card** is JSON: `name` (small letters, digits and hyphens), `kind` (`dip`; other kinds come in
Phase 5), `rule` and `reason` in words, `strategy` (the file), `settings`, `shares`. The card's settings are the idea's own: they name
exactly the settings of the strategy file, and a try without others runs with them. `propose`
adds the pass mark in words and stores it.

**The record** is one line of JSON for each event, added at the end, never rewritten: its number,
the idea, the event, the day, and `prev`, the SHA-256 of the line before it (empty for the first).
Every command first reads the whole record and refuses a broken chain, naming the first line whose
`prev` is not the SHA-256 of the line before it: `record.jsonl: the chain breaks at line 4`. The day comes from `--today`, or the computer's
date without it.

| Event | Needs | Records | Refused when |
|---|---|---|---|
| `proposed` | a card | the card's SHA-256 | a field is missing (`the card has no reason`); the name is in the record (`bbrsi is already in the record`); the kind is not built (`kind "pairs" is not built yet`); the settings are not the strategy file's (`the card's settings are not the strategy's`); `load` refuses the strategy file |
| `approved` | proposed | | already approved (`bbrsi is already approved`); the stored card's text is not the one proposed (`the card of bbrsi was changed after it was proposed`), which every later step refuses too |
| `try` | approved | the try's number, its settings, trades, profit above holding, `good enough` or `failed`, its file | not approved (`bbrsi is not approved`); locked (`bbrsi is locked`); a setting the strategy does not have (`bbrsi has no setting rsi_low`) |
| `refused` | | the reason | |
| `locked` | a try that was good enough | that try's settings, the fingerprint | no try (`bbrsi has not been tried`); the try named failed (`try 2 of bbrsi failed: nothing to lock`); locked already (`bbrsi is locked`) |
| `opened` | locked | the limit for luck, how many ideas opened before | see below |
| `verdict` | opened | the verdict and its numbers, its file | |

- **Older prices** are the days up to 2024-10-31, **newer prices** the days from 2024-11-01 to
  2026-12-31; a later day in the folder is left out. A try hands the strategy the older days only.
- **A try is good enough** with 30 trades or more and a profit above holding after costs; else it
  failed. A failed idea may be tried again, with other settings: each try is counted.
- **The check for a future price** runs before an idea's first try, and again at the lock with the
  settings being locked, both times on the older days only. A reason from it is recorded as `refused`, and the idea is refused for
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

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [ ] C05.1 **new** — `propose` with a full card stores `ideas/<name>/card.json` with the pass mark
      added, and the record's first line is the `proposed` event with number 1, the day given and
      an empty `prev`. Red today: there is no `app/ideas.py`.
      Test: `CardTest.test_propose_stores_the_card`
      Plan: P18 "Idea card"
- [ ] C05.2 **new** — `propose` refuses, with the lines given above and no line added to the
      record: a card without `reason`, a name already in the record, the kind `pairs`, a name with
      a capital letter, settings with one of the strategy file's left out, a strategy file that
      imports `os`, and a home inside the repository. Red today: there is no `propose`.
      Test: `CardTest.test_propose_refuses`
      Plan: P18 "Idea card"; P12 "the results of real ideas"
- [ ] C05.3 **new** — `approve` adds the `approved` event; a second `approve` and an `approve` of a
      name not proposed are refused and add nothing; after one letter of the stored card is
      changed, `approve` is refused with `the card of <name> was changed after it was proposed`.
      Red today: there is no `approve`.
      Test: `ApprovalTest.test_approve_once` and `ApprovalTest.test_a_changed_card`
      Plan: P18 "approval"
- [ ] C05.4 **new** — Each line of the record holds the SHA-256 of the line before it. After a
      number is changed in line 3 of a five-line record, `propose` and `approve` answer
      `record.jsonl: the chain breaks at line 4` and add nothing; after line 3 is taken out,
      `record.jsonl: the chain breaks at line 3`. Red today: there is no `app/record.py`.
      Test: `RecordTest.test_chain` and `RecordTest.test_a_changed_line_stops_everything`
      Plan: P11 "Every idea is counted"
- [ ] C05.5 **new** — `ideas` gives every idea of the record with its state and its number of
      tries, in the order proposed: for a home with one idea proposed, one approved, one failed
      after 2 tries, one refused, one locked and one with a verdict, six lines, the failed one
      `failed, 2 tries` and the refused one with its reason. `python -m app idea list --home <home>`
      prints them. Red today: there is no `ideas`.
      Test: `ListTest.test_every_idea_is_listed`
      Plan: P11 "failures included"; P01 "gets a verdict, and is recorded"
- [ ] C05.6 **new** — `try_older` hands the strategy 2,304 days of an invented set and no more: a
      strategy written in the test that decides to buy on every day when it is handed more than
      2,304 days makes no trade, and the try's record file holds no day after 2024-10-31. The
      check for a future price gets the same 2,304 days: the test puts a function of its own in
      the check's place and reads what it was handed. Red today: there is no `try_older`.
      Test: `TryTest.test_only_older_prices`
      Plan: P42 "The newer prices open only for a locked idea"
- [ ] C05.7 **new** — BBRSI on the invented `dip` set of seed 5000 is `good enough` on its first
      try; `tests/strategies/listed.py` with three trades `failed`. Three tries of one idea are
      numbered 1, 2 and 3, each with its settings, its trades and its profit above holding in the
      record and its file beside the card. Red today: there is no `try_older`.
      Test: `TryTest.test_good_enough_and_failed` and `TryTest.test_every_try_is_counted`
      Plan: P43 "Every try is counted"; P18 "count of tries"
- [ ] C05.8 **new** — A try with `rsi_buy=35` runs with that setting and the card's other
      settings; a try with `rsi_low=35` is refused with `<name> has no setting rsi_low` and is not
      counted. `try_older` on an idea not approved is refused with `<name> is not approved`, and
      after the stored card's text was edited with
      `the card of <name> was changed after it was proposed`. Red today: there is no `try_older`.
      Test: `TryTest.test_settings_of_a_try`, `TryTest.test_no_try_before_approval` and
      `TryTest.test_a_changed_card`
      Plan: P43 "Every try is counted"; P18 "approval"
- [ ] C05.9 **new** — The first try of an idea whose strategy is `planted/tomorrow.py` records
      `refused` with the reason of Day 3 and runs no test: the record has no `try` line. A later
      `try_older`, `lock` or `final` for it answers `<name> was refused: ` and the reason, and adds
      nothing. Red today: there is no `try_older`.
      Test: `TryTest.test_a_cheat_is_refused_for_good`
      Plan: P44 "the planted cheating idea must be refused"
- [ ] C05.10 **new** — `lock` after a good-enough try records `locked` with that try's settings and
      a fingerprint of 64 hex digits; `lock` with try 1 named, after a failed try 2, locks try 1's
      settings. `lock` with no try, and `lock` of a failed try, are refused with the lines of the
      table. `try_older` on a locked idea is refused with `<name> is locked`. Red today: there is
      no `lock`.
      Test: `LockTest.test_lock_stores_settings_and_fingerprint` and `LockTest.test_lock_refuses`
      Plan: P18 "lock"; P30 "A locked idea is stored with a fingerprint of its text and settings"
- [ ] C05.11 **new** — The fingerprint of a strategy file whose lines end in `\r\n` equals that of
      the same file with `\n`; it differs when one digit of the file changes, when one locked
      setting changes, and when one share is taken off the card. Red today: there is no
      fingerprint.
      Test: `LockTest.test_fingerprint`
      Plan: P30 "if the fingerprint differs, it is refused"
- [ ] C05.12 **new** — `final` on BBRSI locked on the `dip` set of seed 5000 records `opened` and
      then `verdict`, with the verdict `pass` and its numbers: the trades, the profit above holding
      after costs and with costs doubled, holding's profit, the chance of luck and the limit
      `0.05`; `final.json` holds no day before 2024-11-01. Each number equals what Day 2's `run`
      with `first` 2024-11-01 and Day 4's functions give for the same strategy and prices. Red
      today: there is no `final`.
      Test: `FinalTest.test_a_final_test_and_its_numbers`
      Plan: P18 "final test, verdict"; P01 "is tested honestly, gets a verdict"
- [ ] C05.13 **new** — A second `final` for the same idea is refused with
      `<name> opened the newer prices on <day>: they open once`, and adds nothing. `final` on an
      idea that is not locked is refused with `<name> is not locked`. Red today: there is no
      `final`.
      Test: `FinalTest.test_the_newer_prices_open_once` and `FinalTest.test_final_needs_a_lock`
      Plan: P31 "opened once for each locked idea"; P42 "once"
- [ ] C05.14 **new** — When one digit of the strategy file is changed after the lock, `final`
      records `refused` with
      `changed after it was locked: <strategy file> is not the file that was locked`; the record
      has no `opened` line for the idea, and the idea does not count for the next idea's limit.
      Red today: there is no `final`.
      Test: `FinalTest.test_changed_after_the_lock`
      Plan: P06 "Refused, with the reason"; P30 "if the fingerprint differs, it is refused"
- [ ] C05.15 **new** — In one home, the first idea's `opened` line holds the limit `0.05`, the
      second idea's `0.025` and the third's `0.0125`, whatever verdicts the earlier ones got.
      Red today: there is no `final`.
      Test: `FinalTest.test_the_limit_halves_with_each_idea`
      Plan: P38 "the limit for luck gets stricter with each one, whatever its kind"; P43 "the limit for luck gets stricter"
- [ ] C05.16 **new** — When the strategy raises an error during the final test, the record ends with
      the idea's `opened` line and no `verdict`; `ideas` gives it as `opened, no verdict`; a second
      `final` is refused as in C05.13; and the idea counts for the next idea's limit. Red today:
      there is no `final`.
      Test: `FinalTest.test_a_final_test_that_breaks_stays_opened`
      Plan: P42 "The newer prices open only for a locked idea, once"
- [ ] C05.17 **new** — `final` on prices that end before 2026-12-31 is refused with
      `the newer prices end on <day>: they are not complete`, and records nothing. Red today: there
      is no `final`.
      Test: `FinalTest.test_newer_prices_not_complete`
      Plan: P31 "so the download comes after that day"
- [ ] C05.18 **new** — `python -m app idea propose <card file> --home <home>`, then `approve`,
      `try`, `lock` and `final`, each as `python -m app idea <word> <name> --home <home>`, with
      `--prices <folder>` for `try` and `final`, `--settings rsi_buy=35` for `try` and `--try 1`
      for `lock`: each prints one line that says what was recorded, or the refusal, and exits 0 or
      1; with `--today 2027-01-04` the event's day is 2027-01-04. With a number changed in line 3
      of the record, each of the six words answers `record.jsonl: the chain breaks at line 4`.
      Red today: `app` knows no `idea`.
      Test: `CommandTest.test_idea_from_card_to_verdict` and
      `CommandTest.test_a_changed_record_stops_every_word`
      Plan: P01 "An idea goes in"
- [ ] C05.19 **new** — `python -m app test` and `python -m app future` on a folder of prices with no
      `invented.txt` use the days up to 2024-10-31 only, and `test` prints
      `the newer prices stay closed: they open for a locked idea, once` after its line; on a folder
      with `invented.txt` they use every day, as on Days 2 and 3. Red today: both use every day of
      any folder.
      Test: `CommandTest.test_newer_prices_stay_closed_outside_the_workflow`
      Plan: P42 "The newer prices open only for a locked idea, once"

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
