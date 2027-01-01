"""The interactive chart's addresses: its two scripts, looked up by name, and its data."""

import json
import pathlib

from app import drawings, points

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
