"""The links to an idea's drawings, and the SVG text of one drawing."""

import html

import numpy as np

from app import figure, files, ideas, prices, strategy


def _charts(name, card, tests):
    """The list of links to each test's drawing of each share of the card."""
    items = [
        f'<li><a href="/idea/{html.escape(name)}/{test}/{share}.svg">'
        f"{html.escape(test)} {html.escape(share)}</a></li>\n"
        for test in tests
        for share in card["shares"]
    ]
    return '<ul data-part="charts">\n' + "".join(items) + "</ul>\n"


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
