# The chart stands still

## What changes

The line of text above the interactive chart has a fixed room, so the chart no longer moves while it is read.
Before, a day with a longer text took a second line and pushed the chart about 25 pixels down, and the
next day pulled it up again, so the page shook under the pointer.

## Why

The maintainer saw it on 2 Jan 2027. A chart that moves while it is read cannot be checked by eye.

## Acceptance criteria

Tick each box in this PR once its evidence is in the PR body; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").

- [x] S-steady-chart.1 **new** — in a real browser 1600 wide, a pairs idea's interactive chart stands at the same
      height with no text above it, with a day alone and with a text of 260 characters, which is all in sight.
      Test: `SteadyChartTest.test_the_text_does_not_move_the_chart`.
      Red today: the text above the chart moves it.
      broken: S-steady-chart.1 the text's room left open → AssertionError: False is not true : the text above the chart moves it
      broken: S-steady-chart.1 room for one line only → AssertionError: False is not true : a part of the text is out of sight

## Verify

```bash
python -m unittest discover -s tests -p "test_steady_chart.py"
```

## Notes

- The room is two lines, and four on a window under 50rem wide; a longer text scrolls inside it.
- The test's window is 1600 wide, so no test fails without the rule for a narrow window. Under the
  pointer, at 1600, 1000 and 390 wide, a pairs idea's chart was measured by hand in Edge on this
  code: it moved 25 or 26 pixels before and not at all after, with no text out of sight.
- **Defect** — found: Day 14 review · cause: implementation · made: none · catchable: review · the text above the interactive chart had no fixed room, so a longer day pushed the chart down and the page shook; the maintainer saw it after Day 14's tracks had merged, no test measured it; fixed in this PR.
