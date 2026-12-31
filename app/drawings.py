"""The links to an idea's drawings, and the SVG text of one drawing."""

import html

import numpy as np

from app import figure, files, ideas, prices, strategy


def _grid(name, card, tests):
    """The images of the last test's drawing of each share; nothing before a test has run.

    The last test is the last one of the page's tests: a try, or the final test once it has a verdict.
    """
    if not tests:
        return ""
    last = list(tests)[-1]
    items = [
        f'<img src="/idea/{html.escape(name)}/{html.escape(last)}/{html.escape(share)}.svg"'
        f' alt="{html.escape(last)} {html.escape(share)}">\n'
        for share in card["shares"]
    ]
    return '<div data-part="chart-grid">\n' + "".join(items) + "</div>\n"


def _charts(name, card, tests):
    """The list of links to each test's drawing of each share of the card, in a closed details."""
    items = [
        f'<li><a href="/idea/{html.escape(name)}/{test}/{share}.svg">'
        f"{html.escape(test)} {html.escape(share)}</a></li>\n"
        for test in tests
        for share in card["shares"]
    ]
    return (
        '<details data-part="all-charts"><summary>all charts</summary>\n'
        '<ul data-part="charts">\n' + "".join(items) + "</ul>\n"
        "</details>\n"
    )


def _drawing_text(home, folder, card, share, file, settings, last, test):
    """The SVG of one share of one test, drawn from the prices its run saw; None if the folder has none."""
    loaded = prices.load(folder)
    if share not in loaded:
        return None
    days, closes = loaded[share]
    whole = prices.Prices(
        seed=None,
        kind="folder",
        days=days,
        shares=[share],
        closes=np.column_stack([closes]),
        falls={share: []},
    )
    cut = ideas._cut(whole, [share], last)
    result = files.result(home, file, test, ("days", "trades"))
    return figure.framed(
        cut, strategy.load(card["strategy"]), settings, result, share, test
    )
