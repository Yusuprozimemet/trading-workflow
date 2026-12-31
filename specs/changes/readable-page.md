# A page that can be read

## What changes

An idea's page opens with its verdict and can be read without knowing the record. Before, the
rule, a file path and raw settings stood above the verdict, each chart was as wide as the page and
cut off its last date, and the record's tables stood open with no titles. The look is that of the
maintainer's site, https://yusup.dev/: black, white and one light blue.

## Why

Day 9 promised a page that reads well and a grid of small charts. Its checks read the page's text
and structure, and nobody had to look at a picture of it.

## Acceptance criteria

Tick each box in this PR once its evidence is in the PR body; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").

- [x] S-readable-page.1 **new** — every text of a drawing lies inside its width, each letter counted
      as 0.62 of the text's size and the closes above 1,000, and no two days or legend texts overlap.
      Test: `DrawingTest.test_no_text_is_cut_off`.
      Red today: the last day, `2026-12-31`, is cut off on the right.
      broken: S-readable-page.1 the left margin 6 units smaller → AssertionError: -1.3599999999999994 not greater than or equal to 0 : 2,345.04 is cut off on the left
      broken: S-readable-page.1 the plot 30 units wider → AssertionError: 669.6 not less than or equal to 640.0 : 2026-12-31 is cut off on the right
- [x] S-readable-page.2 **new** — the first two lines of a strategy's `CHART` have two colours, and
      neither is the price's. Test: `DrawingTest.test_the_two_bands_differ`.
      Red today: `lower` and `upper` are both `darkgray`.
      broken: S-readable-page.2 both bands in one colour → AssertionError: 2 != 3 : two lines look alike: {'price': 'white', 'lower': '#c98a1b', 'upper': '#c98a1b'}
- [x] S-readable-page.3 **new** — the style lays the drawings out as a grid, and the page is wide enough for
      two to a row. Test: `PageTest.test_drawings_stand_side_by_side`.
      Red today: the style has no rule for the drawings.
      broken: S-readable-page.3 a drawing too wide for two to a row → AssertionError: 66.0 not greater than or equal to 81.0 : a row holds one drawing
- [x] S-readable-page.4 **new** — an idea's page holds its state, then its rule, then the record's
      tables in one closed part, each table with a title, the tries with column names, and no
      row or column name with `_` in it. Test: `PageTest.test_the_verdict_comes_first`.
      Red today: the page has no `record-details` part.
      broken: S-readable-page.4 the record tables stand open → AssertionError: -1 not greater than 0 : the record's tables are not in a closed part
- [x] S-readable-page.5 **new** — a page with result cards says its amounts are in the currency of the
      prices, the Stop button says what it ends, and one idea is counted as `1 idea`.
      Test: `PageTest.test_words_say_what_they_mean`.
      Red today: the page says nothing of a currency.
      broken: S-readable-page.5 one idea counted as ideas → AssertionError: False is not true : 1 ideas: 0 pass, 0 fail, 0 not enough evidence, 0 refused, 1 not yet tested

## Verify

```bash
python -m unittest discover -s tests -p "test_reading.py"
```

## Notes

- The site's font is used only where the computer has it: C09.1 lets the page load nothing.
- The verdict stands in the badge and in a card: C09.3 asks for all seven cards.
- **Departure:** `specs/day-07-the-local-page.md` says the count line reads `ideas` whatever the count; one
  idea is now `1 idea`. No criterion holds it.
- The summary keeps the settings' own names, such as `band_days`: they are what `--settings` takes.
- No currency is named, since neither the record nor the prices' files hold one.
- `tests/test_page.py`, `tests/test_chart.py` and `tests/test_buttons.py` are unedited (C09.10).
- **Defect** — found: review · cause: spec · made: none · catchable: auditor · the last date of every
  drawing was cut off: Day 9's spec gave 20 units of room to about 29 of text; fixed in this PR.
- **Defect** — found: review · cause: implementation · made: none · catchable: review · the grid of
  small charts had no style rule, so 20 drawings stood one under the other; fixed in this PR.
- **Defect** — found: track-reviewer · cause: implementation · made: none · catchable: self · the new Stop note promised `no final test` on a page whose final test had run; fixed in this PR.
- **Defect** — found: track-reviewer · cause: implementation · made: none · catchable: self · the page's head was split so that a break of Day 9 no longer applied; fixed in this PR.
- **Defect** — found: track-reviewer · cause: implementation · made: none · catchable: break on purpose · a close of 1,000 or more did not fit the new left margin, and the test drew only smaller ones; fixed in this PR.
- **Defect** — found: track-reviewer · cause: implementation · made: none · catchable: self · the picture for this PR was saved with too few colours, so two lines looked alike; fixed in this PR.
- **Defect** — found: self · cause: implementation · made: none · catchable: self · the new test file imported `test_page` in a way that failed from the repository's root, where CI's seen-red check loads it; fixed in this PR.
- **Defect** — found: CI · cause: implementation · made: none · catchable: self · two of Day 7's breaks report another text on the new page, and this PR had not recorded them again; fixed in this PR.
- **Defect** — found: CI · cause: implementation · made: none · catchable: self · a break of Day 8 painted exits blue, the entries' old colour, so with teal entries it broke nothing; it now takes the entry's own colour, in this PR.
