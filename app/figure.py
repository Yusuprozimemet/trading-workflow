"""The frame of a drawing: its title, the plot of app/chart.py with five days and three closes, and a legend.

The plot is stretched into its window and the frame's own texts are not, so they read the same size
whatever the length of the test.
"""

import decimal
import html

from app import chart, words

WIDTH, HEIGHT = 640, 320
LEFT, TOP, PLOT_WIDTH, PLOT_HEIGHT = 90, 36, 500, 226
# a page shows two drawings to a row, each at about four fifths of its size: the texts allow for it
TITLE_SIZE, TEXT_SIZE = 18, 16
GROUND, INK, SOFT, RULE = "#0d0d0d", "white", "#a3a3a3", "#2b2b2b"


def framed(prices, strategy, settings, result, share, test):
    """The SVG text of one share's drawing for one test, framed with its title, days, closes and legend."""
    days, parts, high, low = chart.drawn(prices, strategy, settings, result, share)
    count = len(days)
    trades = sum(1 for trade in result["trades"] if trade["share"] == share)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}">\n',
        f'<rect class="ground" width="{WIDTH}" height="{HEIGHT}" fill="{GROUND}"/>\n',
        _title(share, test, trades),
        f'<rect class="frame" x="{LEFT}" y="{TOP}" width="{PLOT_WIDTH}" height="{PLOT_HEIGHT}" fill="none" stroke="{RULE}"/>\n',
        f'<svg class="plot" x="{LEFT}" y="{TOP}" width="{PLOT_WIDTH}" height="{PLOT_HEIGHT}" viewBox="0 0 {max(count - 1, 1)} {chart.HEIGHT}" preserveAspectRatio="none" overflow="visible">\n',
        "".join(parts),
        "</svg>\n",
    ]
    out += _days(days, count)
    out += _closes(high, low)
    out += _legend(strategy, trades)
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


def _legend(strategy, trades):
    # a key for each line the strategy draws, and for the marks when the share has any trade
    kinds = ["price", *strategy.chart]
    if trades > 0:
        kinds += ["entry", "exit"]
    colour = chart.colours(strategy)
    items = []
    for i, kind in enumerate(kinds):
        x0 = LEFT + 100 * i
        items.append(
            f'<rect class="key" x="{x0}" y="297" width="12" height="12" fill="{colour[kind]}"/>\n'
        )
        items.append(
            f'<text class="legend" x="{x0 + 18}" y="309" fill="{SOFT}" font-family="sans-serif" '
            f'font-size="{TEXT_SIZE}">{html.escape(kind)}</text>\n'
        )
    return items


def _label(cls, x, y, anchor, text):
    return (
        f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}" fill="{SOFT}" '
        f'font-family="sans-serif" font-size="{TEXT_SIZE}">{html.escape(text)}</text>\n'
    )
