"""The record of ideas: one line of JSON per event, each holding the SHA-256 of the line before it.

A line changed or taken out in the middle breaks the chain at the line after it, and every
step reads the whole record first, so a broken record has nothing added to it. A change to the
last line, or lines cut off at the end, the chain cannot show.
"""

import hashlib
import json
import pathlib

NAME = "record.jsonl"


def read(home):
    """The events in the record, oldest first; [] when the home has no record yet."""
    lines = _raw_lines(home)
    events = []
    for number, raw in enumerate(lines, start=1):
        event = _parse(raw, number)
        # a missing prev is a broken chain too, not a KeyError
        if event.get("prev") != _prev_of(lines, number):
            raise ValueError(f"{NAME}: the chain breaks at line {number}")
        events.append(event)
    return events


def add(home, idea, event, day, **fields):
    """Append one event to the record and return it; a broken record adds nothing."""
    lines = read(home)
    raw = _raw_lines(home)
    # the last line's bytes as the file holds them, so the chain never depends on a re-dump
    prev = hashlib.sha256(raw[-1]).hexdigest() if raw else ""
    line = {
        "number": len(lines) + 1,
        "idea": idea,
        "event": event,
        "day": str(day),
        "prev": prev,
        **fields,
    }
    pathlib.Path(home).mkdir(parents=True, exist_ok=True)
    with open(pathlib.Path(home) / NAME, "ab") as out:
        out.write(json.dumps(line, sort_keys=True).encode("utf8") + b"\n")
    return line


def _raw_lines(home):
    """The record's lines as bytes, without their newline; [] when there is no file."""
    path = pathlib.Path(home) / NAME
    if not path.exists():
        return []
    pieces = path.read_bytes().split(b"\n")
    # the piece after the final newline is empty, and is not a line
    return pieces[:-1]


def _parse(raw, number):
    try:
        event = json.loads(raw.decode("utf8"))
    except ValueError:
        event = None
    if isinstance(event, dict):
        return event
    raise ValueError(f"{NAME}: line {number} is not JSON")


def _prev_of(lines, number):
    if number == 1:
        return ""
    return hashlib.sha256(lines[number - 2]).hexdigest()
