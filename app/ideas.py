"""An idea's steps from its card to its verdict, each recorded in the home's record.

A step refuses before it writes anything: no folder, no card and no record line.
"""

import hashlib
import json
import pathlib
import re

from app import record
from app.download import _inside
from app.strategy import load

FIELDS = ("name", "kind", "rule", "reason", "strategy", "settings", "shares")
KINDS = ("dip",)
PASS_MARK = "good enough with 30 trades or more and a profit above holding after costs on the older prices"
NAME = re.compile(r"[a-z0-9-]+")


def _open(home):
    # the home is checked first, so a home inside the repository is refused before the record is read
    if _inside(home):
        raise ValueError(
            f"{home} is inside the repository: the record of ideas stays outside it"
        )
    return record.read(home)


def _card(home, name):
    return pathlib.Path(home) / "ideas" / name / "card.json"


def propose(home, card_path, today):
    """Store the card of a new idea and record it as proposed; return the record's line."""
    events = _open(home)
    card = json.loads(pathlib.Path(card_path).read_text(encoding="utf8"))
    for field in FIELDS:
        if field not in card:
            raise ValueError(f"the card has no {field}")
    name = card["name"]
    # a name that is not text is refused too: it would not make a folder's name
    if not isinstance(name, str) or not NAME.fullmatch(name):
        raise ValueError(
            f"the name {name} may hold small letters, digits and hyphens only"
        )
    if any(event["idea"] == name for event in events):
        raise ValueError(f"{name} is already in the record")
    if card["kind"] not in KINDS:
        raise ValueError(f'kind "{card["kind"]}" is not built yet')
    strategy = load(card["strategy"])
    if set(card["settings"]) != set(strategy.settings):
        raise ValueError("the card's settings are not the strategy's")
    card["pass_mark"] = PASS_MARK
    text = json.dumps(card, indent=2, sort_keys=True) + "\n"
    data = text.encode("utf8")
    path = _card(home, name)
    path.parent.mkdir(parents=True, exist_ok=True)
    # write_bytes, so the file holds the same bytes on every system
    path.write_bytes(data)
    return record.add(
        home, name, "proposed", today, card_sha256=hashlib.sha256(data).hexdigest()
    )


def _events(events, name):
    mine = [event for event in events if event["idea"] == name]
    if not mine:
        raise ValueError(f"{name} is not in the record")
    return mine


def _unchanged(home, name, mine):
    # a missing card file, or a record without a proposal, counts as changed
    proposed = [event for event in mine if event["event"] == "proposed"]
    path = _card(home, name)
    if not proposed or not path.exists():
        raise ValueError(f"the card of {name} was changed after it was proposed")
    if proposed[0].get("card_sha256") != hashlib.sha256(path.read_bytes()).hexdigest():
        raise ValueError(f"the card of {name} was changed after it was proposed")


def approve(home, name, today):
    """Record that the idea's card, as proposed, is approved; return the record's line."""
    events = _open(home)
    mine = _events(events, name)
    if any(event["event"] == "approved" for event in mine):
        raise ValueError(f"{name} is already approved")
    _unchanged(home, name, mine)
    return record.add(home, name, "approved", today)
