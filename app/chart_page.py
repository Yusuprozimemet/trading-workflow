"""The interactive chart's addresses: its two scripts, looked up by name, its data and its page."""

import functools
import html
import json
import pathlib

from app import drawings, points, style

APP = pathlib.Path(__file__).resolve().parent
# the two scripts by the name in their address, never by a path made from the request
SCRIPTS = {
    "lightweight-charts.js": APP.parent
    / "vendor"
    / "lightweight-charts"
    / "lightweight-charts.standalone.production.js",
    "draw.js": APP / "draw.js",
}


def script(path):
    """The bytes of the script that the address names, or None when it names none."""
    prefix = "/script/"
    if not path.startswith(prefix):
        return None
    name = path[len(prefix) :]
    file = SCRIPTS.get(name)
    if file is None:
        return None
    return file.read_bytes()


def data_text(home, folder, card, share, file, settings, last, test):
    """The data of one share of one test as JSON, the points the drawing is made of; None where it has none."""
    read = drawings._read(home, folder, card, share, file, last, test)
    if read is None:
        return None
    cut, drawn, result = read
    return json.dumps(
        points.points(cut, drawn, settings, result, share), allow_nan=False
    )


DRAWN = (
    ("/idea/", ".svg", "image/svg+xml", drawings._drawing_text),
    ("/chart/", ".json", "application/json", data_text),
)

NOTICE = APP.parent / "vendor" / "lightweight-charts" / "NOTICE"
# the page's policy: its own scripts and style only, and no link out of the page
HEADER = (
    "default-src 'none'; script-src 'self'; connect-src 'self'; "
    "style-src 'unsafe-inline'; img-src 'self' data:"
)
STYLE = """<style>
body { width: calc(100% - 3rem); }
h1 { font-size: 1.5rem; }
[data-part="reading"] { max-width: none; height: 3em; line-height: 1.5; overflow: auto; }
@media (max-width: 50rem) { [data-part="reading"] { height: 6em; } }
#chart { height: 75vh; }
#chart table { margin: 0; }
#chart td { padding: 0; border: 0; }
</style>
"""


def drawn(path):
    """What answers a path: a drawing or data of one test, or the chart's page; None if none of them."""
    for start, end, kind, make in DRAWN:
        if path.startswith(start) and path.endswith(end):
            return path[len(start) : -len(end)], kind, make, None
    if path.startswith("/chart/"):
        rest = path[len("/chart/") :]
        make = functools.partial(page_text, rest.split("/")[0])
        return rest, "text/html", make, HEADER
    return None


def page_text(name, home, folder, card, share, file, settings, last, test):
    """The page of one share of one test, made from its data; None where the data is, so its errors are the data's."""
    text = data_text(home, folder, card, share, file, settings, last, test)
    if text is None:
        return None
    return page(name, test, share, json.loads(text))


def page(name, test, share, data):
    """The page of one share of one test: its title, its links, the chart, the list of trades and the credit."""
    trades = len(data["marks"]) // 2
    title = html.escape(f"{share} · {test} · {trades} trades")
    name, test, share = html.escape(name), html.escape(test), html.escape(share)
    return (
        '<!doctype html>\n<meta charset="utf-8">\n'
        + style.BLOCK
        + STYLE
        + f"<title>{title}</title>\n<h1>{title}</h1>\n"
        + f'<p><a href="/idea/{name}">{name}</a>'
        + f' <a href="/idea/{name}/{test}/{share}.svg">picture</a></p>\n'
        + '<p data-part="reading"></p>\n'
        + f'<div id="chart" data-source="/chart/{name}/{test}/{share}.json"></div>\n'
        + _trades(data["marks"])
        + '<pre data-part="drawn" hidden></pre>\n'
        + _credit()
        + '<script src="/script/lightweight-charts.js"></script>\n'
        + '<script src="/script/draw.js"></script>\n'
    )


def _trades(marks):
    """The table of trades: a row per trade with its side, its entry and exit days and closes."""
    heads = ("trade", "side", "entry", "close", "exit", "close")
    lines = ["<tr>" + "".join(f"<th>{head}</th>" for head in heads) + "</tr>\n"]
    # the marks are in the order of their days: each trade's two are found by its number
    trades = {}
    for mark in marks:
        trades.setdefault(mark["trade"], {})[mark["kind"]] = mark
    for number in sorted(trades):
        entry, exit_ = trades[number]["entry"], trades[number]["exit"]
        # an entry that buys is drawn with an arrow up; the short sale sells first
        side = "long" if entry["shape"] == "arrowUp" else "short"
        cells = (side, entry["time"], entry["close"], exit_["time"], exit_["close"])
        lines.append(
            f'<tr><td><a href="#trade-{number}">{number}</a></td>'
            + "".join(f"<td>{html.escape(str(cell))}</td>" for cell in cells)
            + "</tr>\n"
        )
    return '<table data-part="trades">\n' + "".join(lines) + "</table>\n"


def _credit():
    """The notice of the chart's library, its address made a link, as the credit of the page."""
    text = html.escape(NOTICE.read_text(encoding="utf-8").strip())
    lines = []
    for line in text.splitlines():
        words = []
        for word in line.split(" "):
            if "://" in word:
                word = f'<a href="{word}" rel="noreferrer">{word}</a>'
            words.append(word)
        lines.append(" ".join(words))
    return '<p data-part="credit">' + "<br>".join(lines) + "</p>\n"
