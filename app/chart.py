"""Draws one share of a test as SVG: its closes, the strategy's CHART lines, its PANEL lines, the levels of its LEVELS as dashed lines and the trades' marks.

The drawing is text built here, with no script in it and no address but the one every SVG names.
"""

import html

import numpy as np

HEIGHT = 400
# SVG fills a line as a black shape unless it is told not to, so each line and mark names its colour
# they are read on the page's dark ground; a strategy's first line is amber and its second blue
PRICE_COLOUR, BAND_COLOURS, OTHER_COLOUR = "white", ("#c98a1b", "#4a90e2"), "darkgray"
MARK_COLOURS = {"entry": "#2bc4b0", "exit": "orangered"}
# each PANEL name a colour of its own, none the price's or a mark's: gap yellow, average violet, upper blue, lower amber
PANEL_COLOURS = ("#f2c14e", "#b07cd8", "#4a90e2", "#c98a1b")


def colours(strategy):
    """The colour of each kind a drawing of the strategy can hold: its lines, its panel's lines and its marks."""
    bands = dict.fromkeys(strategy.chart, OTHER_COLOUR)
    bands.update(zip(strategy.chart, BAND_COLOURS))
    panel = dict.fromkeys(strategy.panel, OTHER_COLOUR)
    panel.update(zip(strategy.panel, PANEL_COLOURS))
    return {"price": PRICE_COLOUR, **bands, **panel, **MARK_COLOURS}


def svg(prices, strategy, settings, result, share):
    """The SVG text of one share over the days of the test in result, which the prices' run saw."""
    days, parts, _, _ = drawn(prices, strategy, settings, result, share)
    return _open(len(days)) + "".join(parts) + "</svg>\n"


def drawn(prices, strategy, settings, result, share):
    """The test's days, the lines and marks of one share as SVG strings, and the high and low they are placed between."""
    days, closes, lines = _lines(
        prices, strategy, settings, result, share, strategy.chart
    )
    values = np.concatenate([closes] + [line[~np.isnan(line)] for _, line in lines])
    high, low = values.max(), values.min()
    colour = colours(strategy)
    parts = [
        _polyline(name, line, high, low, colour[name])
        for name, line in [("price", closes), *lines]
    ]
    parts += _marks(result["trades"], share, days, high, low)
    return days, parts, high, low


def _lines(prices, strategy, settings, result, share, names):
    """The test's days, the closes of one share and the named indicators on those days."""
    # the test's days are the record's, so a try is drawn only up to the day its run stopped
    days = [day["day"] for day in result["days"]]
    index = {day.isoformat(): number for number, day in enumerate(prices.days)}
    missing = [day for day in days if day not in index]
    if missing:
        raise ValueError(f"{share}: the folder has no price for {missing[0]}")
    column = prices.shares.index(share)
    rows = [index[day] for day in days]
    closes = prices.closes[rows, column]
    # the indicators are worked out on every day the run saw, as the run worked them out
    indicators = strategy.indicators(prices.closes, settings)
    lines = [(name, indicators[name][:, column][rows]) for name in names]
    return days, closes, lines


def panel(prices, strategy, settings, result, share):
    """The levels of the strategy's LEVELS as dashed lines, the lines of its PANEL for one share as SVG strings, the trades' marks on the first of them, and the high and low they are placed between."""
    days, _, lines = _lines(prices, strategy, settings, result, share, strategy.panel)
    # the levels are the test's settings, as the run read them, not the strategy's own
    levels = [float(settings[name]) for name in strategy.levels]
    values = np.concatenate(
        [np.empty(0), np.array(levels, dtype=float)]
        + [line[~np.isnan(line)] for _, line in lines]
    )
    # a panel with no value has nothing to place between: it is flat
    high, low = (values.max(), values.min()) if values.size else (0.0, 0.0)
    colour = colours(strategy)
    # the levels come first, so the strategy's lines are drawn over them
    parts = [_limit(value, len(days), high, low) for value in levels]
    parts += [_polyline(name, line, high, low, colour[name]) for name, line in lines]
    if lines:
        parts += _marks(result["trades"], share, days, high, low, lines[0][1])
    return parts, high, low


def _open(count):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {count - 1} {HEIGHT}" preserveAspectRatio="none">\n'
    )


def _polyline(name, line, high, low, colour):
    # a day with no value (NaN) has no point; the day's x stays its place in the test
    points = " ".join(
        f"{k:.2f},{_place(v, high, low)}" for k, v in enumerate(line) if not np.isnan(v)
    )
    # the drawing is stretched to its window; the line's width is not
    return (
        f'<polyline class="{html.escape(name)}" fill="none" stroke="{colour}" '
        f'vector-effect="non-scaling-stroke" points="{points}"/>\n'
    )


def _limit(value, count, high, low):
    # a level of the test's settings from the first day to the last, dashed, so it is not read as one of the strategy's lines
    y = _place(value, high, low)
    return (
        f'<line class="limit" x1="0.00" y1="{y}" x2="{count - 1:.2f}" y2="{y}" stroke="{OTHER_COLOUR}" '
        f'stroke-dasharray="4 4" vector-effect="non-scaling-stroke"/>\n'
    )


def _place(value, high, low):
    # 400 at the low and 0 at the high; a flat drawing has every point in the middle
    if high == low:
        return f"{HEIGHT / 2:.2f}"
    return f"{HEIGHT * (high - value) / (high - low):.2f}"


def orders(trade):
    """The entry and the exit of a trade, each its day and close: a short sale's entry is its sale."""
    opened = (trade["bought"], trade["bought_at"])
    closed = (trade["sold"], trade["sold_at"])
    # a short sale opens where it was sold and closes where it was bought back
    if trade.get("side") == "short":
        opened, closed = closed, opened
    return opened, closed


def _marks(trades, share, days, high, low, line=None):
    # each mark sits on its day and close, and carries the record's own texts
    marks = []
    for trade in trades:
        if trade["share"] != share:
            continue
        opened, closed = orders(trade)
        for kind, (day, close) in (("entry", opened), ("exit", closed)):
            at = days.index(day)
            # in the panel a mark stands on its first line, and a day that line has no value has no mark
            value = float(close) if line is None else line[at]
            if np.isnan(value):
                continue
            x = f"{at:.2f}"
            y = _place(value, high, low)
            marks.append(
                f'<circle class="{kind}" cx="{x}" cy="{y}" r="3" fill="{MARK_COLOURS[kind]}" '
                # the stroke is wider than the mark, and stays that width when the drawing is stretched
                f'stroke="{MARK_COLOURS[kind]}" stroke-width="6" vector-effect="non-scaling-stroke" '
                f'data-day="{html.escape(day)}" data-close="{html.escape(close)}"/>\n'
            )
    return marks
