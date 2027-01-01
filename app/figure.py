"""The frame of a drawing: its title, the plot of app/chart.py with five days and three closes, and a legend.

The plot is stretched into its window and the frame's own texts are not, so they read the same size
whatever the length of the test.
"""

import decimal
import html

from app import chart, words

WIDTH, HEIGHT = 640, 320
LEFT, TOP, PLOT_WIDTH, PLOT_HEIGHT = 90, 36, 500, 226
# a strategy with a PANEL is drawn taller, its panel under the plot's days
TALL, PANEL_TOP, PANEL_HEIGHT = 480, 300, 120
# a page shows two drawings to a row, each at about four fifths of its size: the texts allow for it
TITLE_SIZE, TEXT_SIZE = 18, 16
GROUND, INK, SOFT, RULE = "#0d0d0d", "white", "#a3a3a3", "#2b2b2b"


def framed(prices, strategy, settings, result, share, test):
    """The SVG text of one share's drawing for one test, framed with its title, days, closes and legend."""
    days, parts, high, low = chart.drawn(prices, strategy, settings, result, share)
    count = len(days)
    trades = sum(1 for trade in result["trades"] if trade["share"] == share)
    panel = (
        _panel(prices, strategy, settings, result, share, count)
        if strategy.panel
        else []
    )
    height = TALL if panel else HEIGHT
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}">\n',
        f'<rect class="ground" width="{WIDTH}" height="{height}" fill="{GROUND}"/>\n',
        _title(share, test, trades),
        f'<rect class="frame" x="{LEFT}" y="{TOP}" width="{PLOT_WIDTH}" height="{PLOT_HEIGHT}" fill="none" stroke="{RULE}"/>\n',
        f'<svg class="plot" x="{LEFT}" y="{TOP}" width="{PLOT_WIDTH}" height="{PLOT_HEIGHT}" viewBox="0 0 {max(count - 1, 1)} {chart.HEIGHT}" preserveAspectRatio="none" overflow="visible">\n',
        "".join(parts),
        "</svg>\n",
    ]
    out += _days(days, count)
    out += _closes(high, low)
    out += panel
    out += _legend(strategy, trades, bool(panel))
    out.append("</svg>\n")
    return "".join(out)


def _title(share, test, trades):
    text = html.escape(f"{share} · {test} · {trades} trades")
    return f'<text class="title" x="{LEFT}" y="24" fill="{INK}" font-family="sans-serif" font-size="{TITLE_SIZE}">{text}</text>\n'


def _days(days, count):
    # five days spread over the plot, or every day when the test has fewer than five
    picks = (
        list(range(count)) if count < 5 else [k * (count - 1) // 4 for k in range(5)]
    )
    texts = []
    for i in picks:
        x = LEFT + PLOT_WIDTH * i / max(count - 1, 1)
        texts.append(_label("day", f"{x:.2f}", 284, "middle", days[i]))
    return texts


def _closes(high, low):
    # the top and bottom of the plot are the highest and lowest closes and lines; the middle is
    # worked out in decimals, so a half cent rounds up as the money does, not as a float would
    top, bottom = repr(float(high)), repr(float(low))
    middle = str((decimal.Decimal(top) + decimal.Decimal(bottom)) / 2)
    ends = [(top, TOP), (middle, TOP + PLOT_HEIGHT / 2), (bottom, TOP + PLOT_HEIGHT)]
    return [
        f'<text class="close" x="{LEFT - 6}" y="{y:.0f}" fill="{SOFT}" text-anchor="end" dominant-baseline="middle" '
        f'font-family="sans-serif" font-size="{TEXT_SIZE}">{html.escape(words.money(close))}</text>\n'
        for close, y in ends
    ]


def _panel(prices, strategy, settings, result, share, count):
    # the panel is as wide as the plot and its days the plot's, so a day of the gap stands under
    # the same day of the price
    parts, high, low = chart.panel(prices, strategy, settings, result, share)
    levels = [
        f'<text class="level" x="{LEFT - 6}" y="{y}" fill="{SOFT}" text-anchor="end" dominant-baseline="middle" '
        f'font-family="sans-serif" font-size="{TEXT_SIZE}">{float(value):.4f}</text>\n'
        for value, y in ((high, PANEL_TOP), (low, PANEL_TOP + PANEL_HEIGHT))
    ]
    return [
        f'<svg class="panel" x="{LEFT}" y="{PANEL_TOP}" width="{PLOT_WIDTH}" height="{PANEL_HEIGHT}" viewBox="0 0 {max(count - 1, 1)} {chart.HEIGHT}" preserveAspectRatio="none" overflow="visible">\n',
        *parts,
        "</svg>\n",
        *levels,
    ]


def _legend(strategy, trades, panel=False):
    # a key for each line the strategy draws, and for the marks when the share has any trade
    kinds = ["price", *strategy.chart]
    if trades > 0:
        kinds += ["entry", "exit"]
    # under a panel the legend moves below it, the panel's names on a second row
    rows = [(kinds, 433), (strategy.panel, 455)] if panel else [(kinds, 297)]
    colour = chart.colours(strategy)
    items = []
    for names, top in rows:
        for i, kind in enumerate(names):
            x0 = LEFT + 100 * i
            items.append(
                f'<rect class="key" x="{x0}" y="{top}" width="12" height="12" fill="{colour[kind]}"/>\n'
            )
            items.append(
                f'<text class="legend" x="{x0 + 18}" y="{top + 12}" fill="{SOFT}" font-family="sans-serif" '
                f'font-size="{TEXT_SIZE}">{html.escape(kind)}</text>\n'
            )
    return items


def _label(cls, x, y, anchor, text):
    return (
        f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}" fill="{SOFT}" '
        f'font-family="sans-serif" font-size="{TEXT_SIZE}">{html.escape(text)}</text>\n'
    )
