"""An idea's card and a test's record file, read, or a ValueError that says they cannot be read."""

import json
import pathlib


def card(home, name, shares=False):
    """The card of an idea; with shares, a card with no shares cannot be read either."""
    path = pathlib.Path(home) / "ideas" / name / "card.json"
    unread = ValueError(f"{name}: the card cannot be read")
    try:
        value = json.loads(path.read_text(encoding="utf8"))
    except (OSError, ValueError):
        raise unread from None
    needed = ("kind", "shares") if shares else ("kind",)
    if not isinstance(value, dict) or any(key not in value for key in needed):
        raise unread
    return value


def result(home, file, test, needed):
    """A test's record file, which must be a JSON object holding each key of needed."""
    unread = ValueError(f"{test}: the record file cannot be read")
    try:
        value = json.loads(pathlib.Path(home, file).read_text(encoding="utf8"))
    except ValueError:
        raise unread from None
    if not isinstance(value, dict) or any(key not in value for key in needed):
        raise unread
    return value
