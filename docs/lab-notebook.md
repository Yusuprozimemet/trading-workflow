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

## What is being measured

| Question | Evidence it will be judged on |
| --- | --- |

## Retrospective
