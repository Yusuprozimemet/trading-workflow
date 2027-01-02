"""The links to an idea's drawings, and the SVG text of one drawing."""

import html

import numpy as np

from app import figure, files, ideas, prices, strategy


def _grid(name, card, tests):
    """The images of the last test's drawing of each share, each linked to its chart; nothing before a test has run.

    The last test is the last one of the page's tests: a try, or the final test once it has a verdict.
    """
    if not tests:
        return ""
    last = list(tests)[-1]
    items = [
        f'<a href="/chart/{html.escape(name)}/{html.escape(last)}/{html.escape(share)}">'
        f'<img src="/idea/{html.escape(name)}/{html.escape(last)}/{html.escape(share)}.svg"'
        f' alt="{html.escape(last)} {html.escape(share)}"></a>\n'
        for share in card["shares"]
    ]
    return '<div data-part="chart-grid">\n' + "".join(items) + "</div>\n"


def _charts(name, card, tests):
    """The list of each test's chart and drawing of each share of the card, in a closed details."""
    items = [
        f'<li><a href="/chart/{html.escape(name)}/{html.escape(test)}/{html.escape(share)}">'
        f"{html.escape(test)} {html.escape(share)}</a>"
        f' <a href="/idea/{html.escape(name)}/{html.escape(test)}/{html.escape(share)}.svg">picture</a></li>\n'
        for test in tests
        for share in card["shares"]
    ]
    return (
        '<details data-part="all-charts"><summary>all charts</summary>\n'
        '<ul data-part="charts">\n' + "".join(items) + "</ul>\n"
        "</details>\n"
    )


def _read(home, folder, card, share, file, last, test):
    """The prices cut to the test's last day, the strategy and the record's result of one share's test.

    A pairs card is drawn on all the card's shares, in the card's order, so a share of a pair is drawn
    with its partner; any other kind on the one share. None if the folder lacks any of them. The drawing
    and the chart's data both read it, so each rule stands once.
    """
    loaded = prices.load(folder)
    if share not in loaded:
        return None
    drawn = strategy.load(card["strategy"])
    shares = list(card["shares"]) if card["kind"] == "pairs" else [share]
    if any(s not in loaded for s in shares):
        return None
    days = loaded[share][0]
    whole = prices.Prices(
        seed=None,
        kind="folder",
        days=days,
        shares=shares,
        closes=np.column_stack([loaded[s][1] for s in shares]),
        falls={s: [] for s in shares},
    )
    cut = ideas._cut(whole, shares, last)
    result = files.result(home, file, test, ("days", "trades"))
    return cut, drawn, result


def _drawing_text(home, folder, card, share, file, settings, last, test):
    """The SVG of one share of one test, drawn from the prices its run saw; None if the folder has none."""
    read = _read(home, folder, card, share, file, last, test)
    if read is None:
        return None
    cut, drawn, result = read
    return figure.framed(cut, drawn, settings, result, share, test)
