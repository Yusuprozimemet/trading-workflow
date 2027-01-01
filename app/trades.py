"""The trades of each test of an idea, each in a part that stays closed until it is opened."""

import html
import json
import pathlib

from app import by_kind, files, words


def parts(home, mine, kind="dip"):
    """One closed part per try and for the final test, in the record's order; a test with no file
    in the home has none."""
    tests = [
        (f"try-{event['try_number']}", event.get("file"))
        for event in mine
        if event["event"] == "try"
    ]
    locks = [event for event in mine if event["event"] == "locked"]
    verdicts = [event for event in mine if event["event"] == "verdict"]
    if locks and verdicts:
        tests.append(("final", verdicts[-1].get("file")))
    return "".join(_part(home, test, file, kind) for test, file in tests)


def _part(home, test, file, kind):
    if not file or not pathlib.Path(home, file).is_file():
        return ""
    head = f'<details data-part="trades-{html.escape(test)}">'
    try:
        trades = files.result(home, file, test, ("trades",))["trades"]
    except ValueError as error:
        return f"{head}<summary>{html.escape(str(error))}</summary></details>\n"
    fields = by_kind.TRADE_FIELDS[kind]
    header = "".join(f"<th>{words.LABELS[field]}</th>" for field in fields)
    rows = "".join(_row(trade, fields) for trade in trades)
    return (
        f"{head}<summary>{html.escape(test)}: {len(trades)} trades</summary>\n"
        f"<table>\n<tr>{header}</tr>\n{rows}</table>\n</details>\n"
    )


def _row(trade, fields):
    cells = "".join(
        f'<td data-field="{field}">{html.escape(_text(trade.get(field)))}</td>'
        for field in fields
    )
    return f"<tr>{cells}</tr>\n"


def _text(value):
    """The file's own text of a value: a text as it is, anything else as JSON, nothing as empty."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return json.dumps(value)
