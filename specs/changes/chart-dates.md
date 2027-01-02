# The days under the chart

## What changes

The days under the interactive chart can be read. Before, the page's own style for tables (a margin
above, a line under each cell) also reached the table the chart's library draws in, and pushed the
chart about 17 pixels down, so the lower half of the days was cut off, on a computer and on a phone.

## Why

Without its days a chart does not say when a trade happened. C14.12 checks what the library was given
and the size of the chart's box, not what of the drawing can be seen.

## Acceptance criteria

Tick each box in this PR once its evidence is in the PR body; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").

- [x] S-chart-dates.1 **new** — in a real browser, every canvas of the interactive chart, the days'
      among them, lies inside the chart's box above, below and on the right, with one pane and with two.
      Test: `ChartDatesTest.test_the_days_are_not_cut_off`.
      Red today: with two panes the chart is cut off below.
      broken: S-chart-dates.1 the page's table margin left on the chart → AssertionError: False is not true : two panes: the chart is cut off below
      broken: S-chart-dates.1 the page's cell border left on the chart → AssertionError: False is not true : two panes: the chart is cut off below

## Verify

```bash
python -m unittest discover -s tests -p "test_chart_dates.py"
```

## Notes

- The test adds a script of its own to the page and lets the page's policy run it, in the test only.
- It measures where the chart's parts stand, not whether their text is right or easy to read.
- H14.2, the maintainer's look at the chart, is still to do: this was seen on screenshots made for it.
- **Defect** — found: self · cause: implementation · made: none · catchable: review · the page's own table style reached the library's table inside the interactive chart and pushed its days out of the box, which no test measured; fixed in this PR.
- **Defect** — found: track-reviewer · cause: implementation · made: none · catchable: break on purpose · the border break's recorded report hung on the window's height, so CI could have reported the other page; the two-pane page is now measured first, in this PR.
