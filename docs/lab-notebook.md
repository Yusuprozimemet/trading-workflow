# Lab notebook

## Results to date

### Day 01 — Prices: invented, saved and checked (closed 29 Dec 2026)

- **PRs:** 5 of 5 expected: the spec change #3, Tracks A #6, B #8 and C #9, and the close.
- **Criteria:** 11 of 11 ticked, all `new`, each seen red on `main` before its code and broken on
  purpose at least once (24 breaks, `specs/breaks/day-01.json`).
- **Defects:** 41. auditor 17, track-reviewer 19, Track B 1, break on purpose 3, driver reviewer 1.
  Causes: process 22, spec 19. Escapes: 0.
  Catchable earlier: 7 of 41 (D01.18 found by driver reviewer, catchable by spec-change PR; D01.20 found by track-reviewer, catchable by auditor; D01.27 found by Track B, catchable by track-reviewer; D01.28 found by break on purpose, catchable by track-reviewer; D01.36 found by track-reviewer, catchable by auditor; D01.40 found by break on purpose, catchable by track-reviewer; D01.41 found by break on purpose, catchable by track-reviewer).
- **Escapes per day:** 0: all 41 are `made: Day 01`
- **Cost:** the `dashboard-data` branch's rows for Day 1 at the close sum to $3.25 at API list
  prices; the dashboard holds the current figure.
- **Not proven on Windows:** C01.4's no-`\r` half; CI runs Linux (H01.4).

### Day 02 — The tester: strategy files, next-day trades and costs (closed 30 Dec 2026)

- **PRs:** 5 of 5 expected: the spec change #13, Tracks A #14, B #15 and C #18, and the close.
- **Criteria:** 13 of 13 ticked, all `new`, each seen red on `main` before its code and broken on
  purpose at least once (52 breaks, `specs/breaks/day-02.json`).
- **Defects:** 40. auditor 16, track-reviewer 18, Track B 1, self 1, break on purpose 3, CI 1.
  Causes: process 23, spec 17. Escapes: 0.
  Catchable earlier: 2 of 40 (D02.21 found by break on purpose, catchable by track-reviewer; D02.40 found by CI, catchable by auditor).
- **Escapes per day:** 0: all 40 are `made: Day 02`
- **Cost:** the `dashboard-data` branch holds no row for Day 2 at the close (`publish-counts.py`
  found no session of this project on this machine); the dashboard holds the current figure.
- **Departure:** Track B ran its breaks before the track-reviewer's read of the diff (D02.27).
- **Not measured:** the speed of a run that Day 6 needs (H02.2).

### Day 03 — The check for a future price, and the download (closed 30 Dec 2026)

- **PRs:** 6 of 6 expected: the spec change #20, Tracks 0 #23, A #24, B #28 and C #31, and the
  close; one area PR besides, #26, the maintainer's answer that opened Track B's gate.
- **Criteria:** 14 of 14 ticked, 13 `new`, each seen red on `main` before its code, and 1 `hold`
  (C03.13); each broken on purpose at least once (29 breaks, `specs/breaks/day-03.json`).
- **Defects:** 39. auditor 12, track-reviewer 24, review 1, driver reviewer 1, CI 1.
  Causes: process 18, spec 16, implementation 5. Escapes: 0.
  Catchable earlier: 6 of 39 (D03.13 found by driver reviewer, catchable by spec-change PR; D03.14 found by track-reviewer, catchable by auditor; D03.15 found by track-reviewer, catchable by auditor; D03.16 found by track-reviewer, catchable by auditor; D03.32 found by CI, catchable by self; D03.36 found by review, catchable by track-reviewer).
- **Escapes per day:** 0: all 39 are `made: Day 03`
- **Cost:** the `dashboard-data` branch holds no row for Day 3 at the close (`publish-counts.py`
  found no session of this project on this machine); the dashboard holds the current figure.
- **Departures:** two in Track C, recorded in the Notes: `download`'s `feed=None` keyword, and
  `<folder>: no prices` when no file was written.
- **Not run:** the download on real prices, and Alpaca's answer as the spec assumes it (H03.1).

### Day 04 — The verdict: more than holding, the chance of luck, the pass mark (closed 30 Dec 2026)

- **PRs:** 5 of 5 expected: the spec change #35, Tracks A #36, B #37 and C #38, and the close.
- **Criteria:** 10 of 10 ticked, all `new`, each seen red on `main` before its code (C04.2 to
  C04.4 by the missing file that holds their names, D04.15); each broken on purpose at least once
  (26 breaks, `specs/breaks/day-04.json`).
- **Defects:** 30. auditor 9, track-reviewer 19, review 1, driver reviewer 1.
  Causes: process 12, spec 12, implementation 6 (D04.13 and D04.19 retagged by Phase 1's blind relabel, at Day 6's close). Escapes: 0.
  Catchable earlier: 4 of 30 (D04.22 found by track-reviewer, catchable by auditor; D04.26 found by track-reviewer, catchable by auditor; D04.28 found by track-reviewer, catchable by auditor; D04.30 found by driver reviewer, catchable by self).
- **Escapes per day:** 0: all 30 are `made: Day 04`
- **Cost:** the `dashboard-data` branch holds no row for Day 4 at the close (`publish-counts.py`
  found no session of this project on this machine); the dashboard holds the current figure.
- **Finding:** the pass mark for dip ideas, tried on 100 worthless and 100 good invented sets:
  worthless passes 3 times, good 100 (74 trades on average), the counts of the trial before any
  code. Without the limit for luck, 46 worthless sets would pass.
- **Departures:** none from the criteria; two tests no criterion names carry breaks (Notes).
- **Not run:** the first real idea on real prices, which is Phase 1's end and the maintainer's.

### Day 05 — The idea workflow: card, approval, tries, lock, one final test (closed 30 Dec 2026)

- **PRs:** 6 of 6 expected: the spec change #40, Tracks A #43, B #46, C #49 and D #52, and the close.
- **Criteria:** 20 of 20 ticked, all `new`, each seen red on `main` before its code; each broken on
  purpose at least once (77 breaks, `specs/breaks/day-05.json`). C05.19 replaces Day 2's C02.13.
- **Defects:** 46. auditor 11, spec-change PR 1, track-reviewer 28, break on purpose 3, review 1, driver reviewer 2.
  Causes: process 23, spec 12, implementation 11. Escapes: 0.
  Catchable earlier: 7 of 46 (D05.28 found by break on purpose, catchable by track-reviewer; D05.33 found by break on purpose, catchable by track-reviewer; D05.37 found by review, catchable by self; D05.38 found by driver reviewer, catchable by self; D05.39 found by driver reviewer, catchable by self; D05.41 found by track-reviewer, catchable by auditor; D05.46 found by break on purpose, catchable by self).
- **Escapes per day:** 0: all 46 are `made: Day 05`
- **Cost:** the `dashboard-data` branch holds no row for Day 5 at the close (`publish-counts.py`
  found no session of this project on this machine); the dashboard holds the current figure.
- **Finding:** the track-reviewer found 28 of the 46 defects, more than every other layer together;
  the three breaks on purpose that found one each showed a test reading less than its criterion.
- **Departures:** three, in the Notes: Track C's tests in `tests/test_final.py` (In scope changed
  after the fact, D05.38), `final`'s order of refusals, and C05.18's Red today one word on.
- **Not run:** the first real idea, BBRSI, on real prices, which is Phase 1's end and the maintainer's.

### Day 06 — The planted ideas, and BBRSI's card (closed 30 Dec 2026)

- **PRs:** 6 of 6 expected: the spec change #54, Tracks A #58, B #64, C #65 and D #66, and the
  close; two more answered the session's questions (#56, #60).
- **Criteria:** 10 of 10 ticked, all `new`, each seen red on `main` before its code; each broken on
  purpose at least once (27 breaks, `specs/breaks/day-06.json`).
- **Defects:** 21. auditor 6, track-reviewer 11, Track A 1, review 1, CI 1, driver reviewer 1.
  Causes: process 11, spec 7, implementation 3. Escapes: 0.
  Catchable earlier: 4 of 21 (D06.9 found by Track A, catchable by track-reviewer; D06.12 found by CI, catchable by auditor; D06.16 found by review, catchable by track-reviewer; D06.21 found by driver reviewer, catchable by self).
- **Escapes per day:** 0: all 21 are `made: Day 06`
- **Relabelled blind** (Phase 1, Days 4 to 6, 96 lines): stage 94, cause 70, day 95 agree. 20 cause
  disagreements are faults in a brief tagged `process`, read `implementation`: kept (H06.3). Three
  found with code written changed to `implementation` (D04.13, D04.19, D06.9); the rest kept.
- **Cost:** the `dashboard-data` branch holds no row for Day 6 at the close (`publish-counts.py`
  found no session of this project on this machine); the dashboard holds the current figure.
- **Finding:** the workflow gives the five planted dip ideas the right answers: the worthless and
  tuned ideas fail 99 and 100 times in 100, the good one passes 100 times, every cheat is refused.
  The slowest check (9 min on 8 cores) is what split CI's tests into three shards.
- **Departures:** three, in the Notes: `PlantedTest`'s sets worked out per process, not once for
  the class; CI's three shards; each shard stopped at 8 minutes, not 5.
- **Not run:** the first real idea, BBRSI, on real prices (H06.1), which ends Phase 1 and is the
  maintainer's; pairs and trend's planted ideas are Phase 5's (H06.2).

### Day 07 — The local page: every idea and every verdict (closed 31 Dec 2026)

- **PRs:** 5 of 5 expected: the spec change #72, Tracks A #75, B #76 and C #79, and the close; one
  area PR between the Days gave the evidence replay 60 minutes (#69).
- **Criteria:** 11 of 11 ticked, all `new`, each seen red on `main` before its code; each broken on
  purpose at least once (16 breaks, `specs/breaks/day-07.json`).
- **Defects:** 16. auditor 6, track-reviewer 7, review 1, break on purpose 1, CI 1.
  Causes: process 9, spec 6, implementation 1 (D07.14 relabelled at Day 8's close). Escapes: 0.
  Catchable earlier: 3 of 16 (D07.11 found by review, catchable by track-reviewer; D07.15 found by break on purpose, catchable by track-reviewer; D07.16 found by CI, catchable by track-reviewer).
- **Escapes per day:** 0: all 16 are `made: Day 07`
- **Cost:** the `dashboard-data` branch holds no row for Day 7 at the close (`publish-counts.py`
  found no session of this project on this machine); the dashboard holds the current figure.
- **Finding:** `python -m app serve` shows every idea, its state and tries, and each idea's numbers
  as the record holds them, on `127.0.0.1` only: other `Host` names get 403, methods other than
  GET 405, and a changed record 500 with no idea's name. Seven of the 16 defects were
  found by the track-reviewer, all in briefs or diffs before CI.
- **Departures:** none from a criterion. Two of Track A's break reports were re-recorded by Track C
  after an idea's page changed what they answer (D07.16; lesson handed off as H07.4).
- **Not run:** the page on real ideas, which is the maintainer's; the charts and the two buttons are
  Day 8's (H07.1), and what no test checks is handed to Day 8's audit (H07.3).

### Day 08 — Charts, and the buttons to approve or stop (closed 31 Dec 2026)

- **PRs:** 6 of 6 expected: the spec changes #83 and #91, Tracks A #96, B #99 and C #100, and the
  close; one more answered the session's question (#87).
- **Criteria:** 16 of 16 ticked: 13 `new`, each seen red on `main` before its code, and 3 `hold`
  (C08.12, C08.13, C08.16); each broken on purpose at least once (37 breaks,
  `specs/breaks/day-08.json`).
- **Defects:** 25. auditor 9, track-reviewer 8, seen red 1, review 5, break on purpose 2.
  Causes: spec 13, implementation 7, process 5. Escapes: 0.
  Catchable earlier: 7 of 25 (D08.9 found by review, catchable by auditor; D08.10 found by seen red, catchable by auditor; D08.13 found by track-reviewer, catchable by auditor; D08.16 found by review, catchable by auditor; D08.19 found by review, catchable by track-reviewer; D08.24 found by review, catchable by track-reviewer; D08.25 found by review, catchable by track-reviewer).
- **Escapes per day:** 0: all 25 are `made: Day 08`
- **Relabelled blind** (Phase 2, Days 7 and 8, 41 lines): stage 38, cause 28, day 41 agree. 12 cause
  disagreements are `process` read `implementation`: eight faults in a brief kept (H06.3), D07.14
  changed to `implementation`, three kept; three stage and one more cause disagreement kept.
- **Cost:** the `dashboard-data` branch holds no row for Day 8 at the close (`publish-counts.py`
  found no session of this project on this machine); the dashboard holds the current figure.
- **Finding:** with `serve --prices`, each idea's page links a drawing of every test: the price,
  the strategy's bands with the test's own settings, and a mark on each trade, with no day after
  the older prices for a try. Approve and Stop are buttons that need the page's token and this
  computer's `Origin`; a stopped idea does nothing more. 13 of the 25 defects were the spec's, 9
  found by the auditor before any code; the lines had no colour until a reader looked (D08.16).
- **Departures:** one, in the Notes: the colours of the drawing are held by a test no criterion
  names (D08.16).
- **Not run:** the page and a chart on real prices, and whether a chart reads well by eye (H08.1);
  whether a browser sends `Origin` on another site's form (the spec's "Assumed"). Both are the
  maintainer's, at the main stopping point of `plan.md`.

### Day 09 — A page that reads well (closed 31 Dec 2026)

- **PRs:** 7 of 7 expected: the specs of Days 9 to 13 #104 and the spec change #107, Tracks A #110,
  B #113, C #116 and D #119, and the close; the notes #103 came before them, and Day 14's spec #105
  between them.
- **Criteria:** 13 of 13 ticked: 12 `new`, each seen red on `main` before its code, and 1 `hold`
  (C09.10); each broken on purpose at least once (25 breaks, `specs/breaks/day-09.json`).
- **Defects:** 52. spec-change PR 1, auditor 15, track-reviewer 29, self 5, break on purpose 2.
  Causes: spec 25, process 22, implementation 5 (D09.38, D09.39, D09.44, D09.49 and D09.50
  relabelled at this close). Escapes: 0.
  Catchable earlier: 15 of 52 (D09.2 found by track-reviewer, catchable by spec-change PR; D09.3 found by track-reviewer, catchable by spec-change PR; D09.4 found by track-reviewer, catchable by spec-change PR; D09.5 found by track-reviewer, catchable by spec-change PR; D09.6 found by track-reviewer, catchable by spec-change PR; D09.7 found by track-reviewer, catchable by spec-change PR; D09.8 found by track-reviewer, catchable by spec-change PR; D09.9 found by track-reviewer, catchable by spec-change PR; D09.10 found by track-reviewer, catchable by spec-change PR; D09.32 found by self, catchable by spec-change PR; D09.35 found by break on purpose, catchable by track-reviewer; D09.36 found by self, catchable by track-reviewer; D09.37 found by self, catchable by spec-change PR; D09.46 found by self, catchable by track-reviewer; D09.52 found by break on purpose, catchable by track-reviewer).
- **Escapes per day:** 0: all 52 are `made: Day 09`
- **Relabelled blind** (Phase 2's last close, Day 9 only, 52 lines): stage 42, cause 32, day 52
  agree. Ten stage disagreements kept (found at the spec-change PR, before any code); of 20 cause
  disagreements, five tests that let wrong code pass changed to `implementation`, fifteen kept (H06.3).
- **Cost:** the `dashboard-data` branch's rows for Day 9 at the close sum to $7.31 at API list
  prices; the dashboard holds the current figure.
- **Finding:** an idea's page opens with its state, coloured, and a summary of seven cards whose
  numbers are rounded by tested code beside the record's own texts; each test lists its trades
  in a closed part; with prices, the last test's small charts stand in a grid, each drawing in a
  frame with a title, days, closes and a legend; a card or record file that cannot be read gets a
  500 naming it, not a closed connection. 29 of the 52 defects were found by the track-reviewer,
  15 by the auditor before any code; three tracks went over 400 changed lines with nothing sizing
  them beforehand (D09.32, D09.37).
- **Departures:** none from a criterion; three tracks carry the repository's first `Oversized:` lines.
- **Not run:** whether the page reads well by eye, on real ideas and prices, which is the
  maintainer's at the stop after Phase 2; H09.2's unchecked rest of H08.3.

### Day 10 — Short sales, and the check for a future price on cut-off prices (closed 1 Jan 2027)

- **PRs:** 6 of 6 expected: the spec change #129, Tracks 0 #136, A #139, B #140 and C #147, and
  the close; the spec itself came with Day 9's, #104.
- **Criteria:** 13 of 13 ticked: 10 `new`, each seen red on `main` before its code, and 3 `hold`
  (C10.7, C10.9, C10.10); each broken on purpose at least once (20 breaks, `specs/breaks/day-10.json`).
- **Defects:** 47. auditor 16, track-reviewer 25, review 3, driver reviewer 2, CI 1.
  Causes: process 24, spec 21, implementation 2 (D10.29 and D10.37 retagged by Phase 5's blind
  relabel, at Day 14's close). Escapes: 0.
  Catchable earlier: 9 of 47 (D10.1 found by track-reviewer, catchable by spec-change PR; D10.2 found by track-reviewer, catchable by spec-change PR; D10.3 found by track-reviewer, catchable by spec-change PR; D10.20 found by driver reviewer, catchable by spec-change PR; D10.29 found by review, catchable by track-reviewer; D10.34 found by track-reviewer, catchable by auditor; D10.39 found by review, catchable by track-reviewer; D10.40 found by driver reviewer, catchable by auditor; D10.47 found by CI, catchable by review).
- **Escapes per day:** 0: all 47 are `made: Day 10`
- **Cost:** the `dashboard-data` branch has no rows for Day 10 at the close (`publish-counts.py`:
  no session of this project on the closing machine); the dashboard holds the figure once counted.
- **Finding:** the tester sells a share it does not own, charges 2% a year to borrow it, and counts
  an open short sale at nothing in the account's value (1,999.00, not 2,999.00 or 3,999.00); the
  future check runs each strategy again on prices cut off after a day, and refuses three cheats
  that compare shares, which doubling later prices cannot see. The cut-off costs time: the Verify
  files took 504 s together. 25 of the 47 defects were found by the track-reviewer, 16 by the
  auditor; rewriting the tester and the check left twelve earlier breaks without their code: eleven
  retired, one recorded again (D10.39, D10.46), and one earlier break's report changed, which only CI's replay saw (D10.47).
- **Departures:** C10.7's break fails on the values, and never reaches the profit it names (D10.34).
- **Not run:** a short sale's marks on a drawing (swapped until Day 13); H10.4's rare cheat and
  H10.5's newer prices, both the maintainer's before BBRSI's final test.

### Day 11 — Pairs: the rule, its invented prices and its planted ideas (closed 1 Jan 2027)

- **PRs:** 7 of 7 expected: the spec change #151, Tracks A #154, B #157, D #160, C #161 and E
  #164, and the close; and one area PR, #166, that split the breaks replay to unblock Track E.
- **Criteria:** 15 of 15 ticked: 13 `new`, each seen red on `main` before its code (three slow
  tests of C11.11 excepted), and 2 `hold` (C11.14, C11.15); each broken on purpose at least once
  (30 breaks, `specs/breaks/day-11.json`, Track B's six recorded at the close, D11.48).
- **Defects:** 48. auditor 12, track-reviewer 23, self 6, Track A 1, review 1, break on purpose 1, CI 2, close 1, rehearsal 1.
  Causes: process 23, spec 18, implementation 7 (D11.32 and D11.33 retagged by Phase 5's blind
  relabel, at Day 14's close). Escapes: 0.
  Catchable earlier: 10 of 48 (D11.1 found by track-reviewer, catchable by spec-change PR; D11.2 found by track-reviewer, catchable by spec-change PR; D11.3 found by track-reviewer, catchable by spec-change PR; D11.16 found by review, catchable by spec-change PR; D11.17 found by self, catchable by spec-change PR; D11.24 found by track-reviewer, catchable by spec-change PR; D11.41 found by CI, catchable by self; D11.46 found by CI, catchable by self; D11.47 found by close, catchable by spec-change PR; D11.48 found by rehearsal, catchable by self).
- **Escapes per day:** 0 from a day; 4 `made: none` (D11.43, D11.44, D11.45, D11.46); 44 of the 48 are `made: Day 11`
- **Cost:** the `dashboard-data` branch has no rows for Day 11 at the close (`publish-counts.py`:
  no session of this project on the closing machine); the dashboard holds the figure once counted.
- **Finding:** a pairs idea runs through the same tester and workflow as a dip idea. On invented
  pairs the pass mark holds: worthless passes in 0 of 100 sets (15 with too few pairs), good in
  100 of 100 with 108 pairs on average. The planted pairs ideas all get their answers: worthless
  not a pass in 100 of 100, tuned in 99 of 100 (9 tries each), good a pass in 100 of 100, the
  three cheats and the changed idea refused. The slow runs cost a CI limit: Track E's breaks
  replay was cancelled at 30 minutes until its breaks ran on three sets each (D11.41) and the
  replay was split over four jobs (#166).
- **Departures:** three slow tests of C11.11 not seen red; twelve auditor Defect lines retagged
  at the close (D11.47);
  Track B's six breaks recorded in the manifest at the close (D11.48).
- **Not run:** a real pairs idea on real prices (H11.3, after Day 13, after BBRSI's final test, H11.6).

### Day 12 — Trend: the MACD rule, its invented prices and its planted ideas (closed 1 Jan 2027)

- **PRs:** 6 of 6 expected: the spec change #178, Tracks A #181, B #182, C #183 and D #184, and
  the close.
- **Criteria:** 12 of 12 ticked: 11 `new`, each seen red on `main` before its code, and 1 `hold`
  (C12.12); each broken on purpose at least once (21 breaks, `specs/breaks/day-12.json`), and
  four earlier breaks pinned (C11.14, C11.15 and two of Day 6's, D12.18, D12.20).
- **Defects:** 28. auditor 6, track-reviewer 15, review 5, CI 1, close 1.
  Causes: spec 14, process 13, implementation 1 (D12.11 retagged by Phase 5's blind relabel, at
  Day 14's close). Escapes: 0.
  Catchable earlier: 13 of 28 (D12.1 found by track-reviewer, catchable by spec-change PR; D12.2 found by track-reviewer, catchable by spec-change PR; D12.9 found by review, catchable by track-reviewer; D12.10 found by review, catchable by self; D12.12 found by track-reviewer, catchable by auditor; D12.15 found by review, catchable by track-reviewer; D12.17 found by track-reviewer, catchable by auditor; D12.18 found by track-reviewer, catchable by auditor; D12.19 found by review, catchable by self; D12.20 found by track-reviewer, catchable by auditor; D12.21 found by CI, catchable by self; D12.25 found by review, catchable by self; D12.26 found by track-reviewer, catchable by auditor).
- **Escapes per day:** 0 from a day; all 28 are `made: Day 12`
- **Cost:** the `dashboard-data` branch has no rows for Day 12 at the close (`publish-counts.py`:
  no session of this project on the closing machine); the dashboard holds the figure once counted.
- **Finding:** a trend idea, MACD 12, 26 and 9, runs through the same tester and workflow as a
  dip idea, with no change to the tester. On invented prices whose direction turns every 40
  days the pass mark holds: worthless passes in 0 of 100 sets (20 with too little evidence),
  good in 100 of 100 with 304 trades on average. The planted trend ideas all get their answers:
  worthless and tuned (27 tries each) not a pass in 100 of 100, good a pass in 100 of 100, the
  three cheats and the changed idea refused. The rule earns at the turns, not along a long
  trend: that is a statement about the invented prices. The cost is CI time: `main`'s shard 1
  ran 7 min 57 s of its 8 after the last track (D12.28).
- **Departures:** three earlier breaks pinned that the spec did not name or said needed nothing
  (D12.18, D12.20); C12.8's trade counts differ by one from the spec's (D12.17).
- **Not run:** a real trend idea on real prices (H12.2, the maintainer's); a fifth shard (H12.5);
  whether the doubling check of Day 3 comes out beside the cut-off (H10.2; settled after the close:
  both stay).

### Day 13 — The chart of a pair's gap (closed 1 Jan 2027)

- **PRs:** 6 against 5 expected: the spec changes #189 and #195 (D13.15), Tracks A #193, B #197
  and C #198, and the close.
- **Criteria:** 11 of 11 ticked: 7 `new`, each seen red on `main` before its code, and 4 `hold`
  (C13.8 to C13.11); 13 breaks recorded (`specs/breaks/day-13.json`), two of them by the close
  (D13.26) and one the hold of a dip drawing that no criterion names (`DipDrawingTest`), and Day
  8's exit break re-recorded.
- **Defects:** 26. auditor 5, track-reviewer 14, self 3, review 1, driver reviewer 1, CI 1, close 1.
  Causes: process 15, spec 7, implementation 4. Escapes: 0.
  Catchable earlier: 4 of 26 (D13.1 found by track-reviewer, catchable by spec-change PR; D13.7 found by driver reviewer, catchable by spec-change PR; D13.15 found by CI, catchable by auditor; D13.26 found by close, catchable by self).
- **Escapes per day:** 0 from a day; all 26 are `made: Day 13`
- **Cost:** the `dashboard-data` branch has no rows for Day 13 at the close (`publish-counts.py`:
  no session of this project on the closing machine); the dashboard holds the figure once counted.
- **Finding:** every drawing of a pairs idea answered 500 from Day 11 to Day 13, and no test read
  one (the Day's Notes). A share of a pair is now drawn with its partner's prices, with the gap,
  its average and both bands under the price, and a mark for every trade, a short sale's where it
  was sold and bought back. 14 of the 26 defects were found by the track-reviewer, 9 of them on a
  brief before any code.
- **Departures:** the panel's lines and marks are built in `app/chart.py`, not `app/figure.py`;
  the served picture is committed under `docs/pictures/` (both in the Day's Notes).
- **Not looked at:** the picture of the gap chart (H13.4): nobody said in #198 that they looked.
- **Not run:** the real pairs idea on real prices (H11.3, the maintainer's).

### Day 14 — An interactive chart (closed 2 Jan 2027)

- **PRs:** 8 against 7 expected: the spec change #202, the go-ahead after the stop #204, Tracks A
  #206, B #207, C #208, D #209 and E #210, and the close.
- **Criteria:** 14 of 14 ticked: 12 `new`, each seen red on `main` before its code, and 2 `hold`
  (C14.10, C14.11); 26 breaks recorded (`specs/breaks/day-14.json`), one of them Day 9's grid break
  re-recorded (D14.57).
- **Defects:** 72. auditor 19, spec-change PR 1, track-reviewer 41, self 4, review 2, CI 2, driver reviewer 2, close 1.
  Causes: spec 32, process 27, implementation 12, environment 1. Escapes: 0.
  Catchable earlier: 21 of 72 (D14.1 to D14.12 found at the spec-change PR, catchable by it; D14.36, D14.53, D14.54, D14.57, D14.61 and D14.70 catchable by the track-reviewer; D14.69 found by close, D14.71 found by CI and D14.72 found by driver reviewer, catchable by self).
- **Escapes per day:** 0 from a day; all 72 are `made: Day 14`
- **Cost:** the `dashboard-data` branch has no rows for Day 14 at the close (`publish-counts.py`:
  no session of this project on the closing machine); the dashboard holds the figure once counted.
- **Finding:** a test can be opened as a chart the reader zooms and drags, drawn by a fixed copy of
  a library kept in the repository, with every number from the same code as the SVG drawing and a
  headless browser in CI checking what the library was given. 41 of the 72 defects were found by the
  track-reviewer: 11 at the spec-change PR and 17 on a brief, all before any code. Phase 5's blind relabel agreed on the stage
  of 186 of 219 defects and the cause of 165; five causes were retagged.
- **Departures:** Track A's three Defect lines reached the Notes only at the close, renumbered
  D14.66 to D14.68 (D14.69); CI's replay refused a module named as a test on the close's first
  push (D14.71); the closing PR miscounted its kept relabel tags (D14.72).
- **Looked at:** the interactive chart (H14.2), by the maintainer on 2 Jan 2027: "looks good", and
  BBRSI's RSI is wanted under the price (H14.6). Its days were cut off until #219.
- **Not run:** the real pairs and trend ideas on real prices (H11.3, H12.2, the maintainer's).

### Day 15 — The RSI under the price (closed 2 Jan 2027)

- **PRs:** 7 against 5 expected: the spec change #221, Tracks A #224, B #225, C #226 and D #227,
  the maintainer's answer to the question in #228 (#229), and the close.
- **Criteria:** 11 of 11 ticked: 8 `new`, each seen red on `main` before its code, and 3 `hold`
  (C15.8, C15.9, C15.10); 18 breaks recorded (`specs/breaks/day-15.json`). Track A re-recorded two of
  Day 13's breaks, Track C retired one of Day 14's and Track D re-recorded the chart-dates short
  spec's two (D15.31).
- **Defects:** 31. auditor 12, track-reviewer 14, Track D 1, self 1, review 2, driver reviewer 1.
  Causes: process 18, spec 13. Escapes: 0.
  Catchable earlier: 4 of 31 (D15.16 found by review, catchable by track-reviewer; D15.26 found by track-reviewer, catchable by auditor; D15.28 found by Track D, catchable by track-reviewer; D15.31 found by driver reviewer, catchable by track-reviewer); off the found: list in catchable: D15.23, D15.29.
- **Escapes per day:** 0: all 31 are `made: Day 15`
- **Cost:** the `dashboard-data` branch has no rows for Day 15 at the close (`publish-counts.py`:
  no session of this project on the closing machine); the dashboard holds the figure once counted.
- **Finding:** a strategy file now says which of its settings are limits (`LEVELS`), and both
  charts draw them in the RSI's own part, under the price, with each part's lines named at its
  left. BBRSI's decisions are unchanged (C15.8). 14 of the 31 defects were found by the
  track-reviewer, 6 of them on a brief, before any code.
- **Departures:** Track B ran its breaks before the diff review and ran them again after it
  (D15.23); the main session stashed the tree while the implementer was editing it (D15.29); Track
  D left the chart-dates short spec's two `broken:` lines on the old report (D15.31). The browser
  tests skip on the closing machine, which has no browser: they were seen red and broken on a
  headless shell fetched into `/tmp` (H15.3), and pass in CI.
- **Looked at:** a BBRSI chart and a pairs chart of invented prices, by the maintainer on 2 Jan
  2027 (H15.1, #229): the two parts can be told apart on both.
- **Not run:** the real pairs and trend ideas on real prices (H11.3, H12.2, the maintainer's).

## What is being measured

| Question | Evidence it will be judged on |
| --- | --- |

## Retrospective
