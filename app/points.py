"""The numbers of one share's drawing as data, in the form the chart library takes.

It works out no number the drawing does not: the days, closes and lines are the chart's, and so are the
colours and the orders of a trade, so what the page draws and what it reads are one set of numbers.
"""

import numpy as np

from app import chart


def points(prices, strategy, settings, result, share):
    """The price, the strategy's CHART and PANEL lines and the trades' marks of one share, as plain numbers and texts.

    A strategy with LEVELS adds them as a fourth key, each level's value read from the test's settings.
    """
    names = [*strategy.chart, *strategy.panel]
    days, closes, found = chart._lines(prices, strategy, settings, result, share, names)
    colour = chart.colours(strategy)
    series = dict(found)
    lines = [_line("price", 2, colour, days, closes)]
    lines += [_line(name, 2, colour, days, series[name]) for name in strategy.chart]
    panel = [_line(name, 4, colour, days, series[name]) for name in strategy.panel]
    data = {"lines": lines, "panel": panel, "marks": _marks(result["trades"], share)}
    if strategy.levels:
        data["levels"] = [
            {"name": n, "value": float(settings[n])} for n in strategy.levels
        ]
    return data


def _line(name, precision, colour, days, values):
    # a day with no value has no point: NaN is not a number JSON can write
    points = [
        {"time": day} if np.isnan(value) else {"time": day, "value": float(value)}
        for day, value in zip(days, values)
    ]
    return {
        "name": name,
        "precision": precision,
        "color": colour[name],
        "points": points,
    }


def _marks(trades, share):
    # the share's trades in the order of their entry days, each numbered from 1, then all the marks by day
    own = sorted(
        (trade for trade in trades if trade["share"] == share),
        key=lambda trade: chart.orders(trade)[0][0],
    )
    marks = []
    for number, trade in enumerate(own, 1):
        for kind, (day, close) in zip(("entry", "exit"), chart.orders(trade)):
            # an order that buys is drawn as an arrow up below the day, one that sells as an arrow down above it
            buys = day == trade["bought"]
            marks.append(
                {
                    "time": day,
                    "trade": number,
                    "kind": kind,
                    "close": close,
                    "position": "belowBar" if buys else "aboveBar",
                    "shape": "arrowUp" if buys else "arrowDown",
                    "color": chart.MARK_COLOURS[kind],
                }
            )
    return sorted(marks, key=lambda mark: mark["time"])
