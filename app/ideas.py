"""An idea's steps from its card to its verdict, each recorded in the home's record.

A step refuses before it writes anything: no folder, no card and no record line.
"""

import datetime
import hashlib
import json
import pathlib
import re

from app import record
from app.download import _inside
from app.future import uses_the_future
from app.pairs_judgment import judgment_of, pairs_verdict
from app.prices import Prices
from app.strategy import load
from app.tester import run
from app.verdict import above_holding, limit, luck, verdict

FIELDS = ("name", "kind", "rule", "reason", "strategy", "settings", "shares")
KINDS = ("dip", "pairs", "trend")
PASS_MARK = "good enough with 30 trades or more and a profit above holding after costs on the older prices"
PAIRS_PASS_MARK = (
    "good enough with 30 pairs or more and a profit after costs on the older prices"
)
NAME = re.compile(r"[a-z0-9-]+")
# the older prices end here: the newer ones open only for a locked idea
LAST_OLDER = datetime.date(2024, 10, 31)
# the newer prices open once, for a locked idea, and run from their first day to this one
FIRST_NEWER = datetime.date(2024, 11, 1)
LAST_NEWER = datetime.date(2026, 12, 31)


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
    if card["kind"] == "pairs":
        card["pass_mark"] = PAIRS_PASS_MARK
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
    _stopped(name, mine)
    if any(event["event"] == "approved" for event in mine):
        raise ValueError(f"{name} is already approved")
    _unchanged(home, name, mine)
    return record.add(home, name, "approved", today)


def stop(home, name, today):
    """Record that the idea does nothing more; return the record's line."""
    events = _open(home)
    mine = _events(events, name)
    _stopped(name, mine)
    return record.add(home, name, "stopped", today)


def _older(prices, shares):
    return _cut(prices, shares, LAST_OLDER)


def _cut(prices, shares, last):
    # the card's shares, in the card's order, and only the days up to last
    for share in shares:
        if share not in prices.shares:
            raise ValueError(f"the prices have no {share}")
    days = [day for day in prices.days if day <= last]
    columns = [prices.shares.index(share) for share in shares]
    closes = prices.closes[: len(days)][:, columns]
    falls = {
        share: [day for day in prices.falls[share] if day <= last] for share in shares
    }
    return Prices(prices.seed, prices.kind, days, list(shares), closes, falls)


def _refused(name, mine):
    for event in mine:
        if event["event"] == "refused":
            raise ValueError(f"{name} was refused: {event['reason']}")


def _stopped(name, mine):
    for event in mine:
        if event["event"] == "stopped":
            raise ValueError(f"{name} was stopped on {event['day']}")


def _stored(home, name):
    return json.loads(_card(home, name).read_text(encoding="utf8"))


def _refuse(home, name, today, reason):
    record.add(home, name, "refused", today, reason=reason)
    raise ValueError(f"{name} was refused: {reason}")


def _tries(mine):
    return [event for event in mine if event["event"] == "try"]


def _try_fields(kind, result, older):
    """The trades, the measure and whether the try is good enough, as the kind is judged."""
    # a pairs idea is judged on its pairs and its own profit, a dip idea on its trades and its profit above holding
    if kind == "pairs":
        judgment = judgment_of(result, older)
        good = judgment.pairs >= 30 and judgment.profit > 0
        return judgment.pairs, {"profit": str(judgment.profit)}, good
    above = above_holding(result, older)
    good = len(result.trades) >= 30 and above.profit > 0
    return len(result.trades), {"above_holding": str(above.profit)}, good


def try_older(home, name, prices, today, settings=None):
    """Run the idea on the older prices and record the try; return the record's line."""
    events = _open(home)
    mine = _events(events, name)
    _stopped(name, mine)
    _refused(name, mine)
    if not any(event["event"] == "approved" for event in mine):
        raise ValueError(f"{name} is not approved")
    _unchanged(home, name, mine)
    if any(event["event"] == "locked" for event in mine):
        raise ValueError(f"{name} is locked")
    card = _stored(home, name)
    strategy = load(card["strategy"])
    for key in settings or {}:
        if key not in strategy.settings:
            raise ValueError(f"{name} has no setting {key}")
    older = _older(prices, card["shares"])
    chosen = {**card["settings"], **(settings or {})}
    tries = _tries(mine)
    # the check for a future price runs once, on the idea's first try
    if not tries:
        reason = uses_the_future(strategy, older, chosen)
        if reason is not None:
            _refuse(home, name, today, reason)
    result = run(strategy, older, chosen)
    k = len(tries) + 1
    file = f"ideas/{name}/try-{k}.json"
    text = json.dumps(result.to_dict(), indent=2) + "\n"
    pathlib.Path(home, file).write_bytes(text.encode("utf8"))
    trades, measure, good = _try_fields(card["kind"], result, older)
    return record.add(
        home,
        name,
        "try",
        today,
        try_number=k,
        settings=chosen,
        trades=trades,
        **measure,
        outcome="good enough" if good else "failed",
        file=file,
    )


def lock(home, name, prices, today, try_number=None):
    """Lock the idea on one of its tries, with a fingerprint of its text; return the record's line."""
    events = _open(home)
    mine = _events(events, name)
    _stopped(name, mine)
    _refused(name, mine)
    _unchanged(home, name, mine)
    if any(event["event"] == "locked" for event in mine):
        raise ValueError(f"{name} is locked")
    tries = _tries(mine)
    if not tries:
        raise ValueError(f"{name} has not been tried")
    if try_number is None:
        chosen = tries[-1]
    else:
        named = [event for event in tries if event["try_number"] == try_number]
        if not named:
            raise ValueError(f"{name} has no try {try_number}")
        chosen = named[0]
    k = chosen["try_number"]
    if chosen["outcome"] == "failed":
        raise ValueError(f"try {k} of {name} failed: nothing to lock")
    card = _stored(home, name)
    strategy = load(card["strategy"])
    older = _older(prices, card["shares"])
    settings = chosen["settings"]
    reason = uses_the_future(strategy, older, settings)
    if reason is not None:
        _refuse(home, name, today, reason)
    digest = fingerprint(card["strategy"], settings, card["shares"], card["kind"])
    return record.add(
        home,
        name,
        "locked",
        today,
        try_number=k,
        settings=settings,
        fingerprint=digest,
    )


def fingerprint(strategy_path, settings, shares, kind):
    """A sha256 of the strategy's text, its settings, its shares and its kind."""
    # the line endings are made \n first, so the same file on another system keeps its digest
    text = pathlib.Path(strategy_path).read_bytes().decode("utf8")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # one JSON list, so two different inputs cannot give the same text
    data = json.dumps([text, settings, list(shares), kind], sort_keys=True)
    return hashlib.sha256(data.encode("utf8")).hexdigest()


def final(home, name, prices, today):
    """Open the newer prices once for a locked idea, and record its verdict; return the record's line."""
    events = _open(home)
    mine = _events(events, name)
    _stopped(name, mine)
    _refused(name, mine)
    opened = [event for event in mine if event["event"] == "opened"]
    if opened:
        day = opened[0]["day"]
        raise ValueError(f"{name} opened the newer prices on {day}: they open once")
    _unchanged(home, name, mine)
    locked = [event for event in mine if event["event"] == "locked"]
    if not locked:
        raise ValueError(f"{name} is not locked")
    card = _stored(home, name)
    newer = _cut(prices, card["shares"], LAST_NEWER)
    if not newer.days or newer.days[-1] < LAST_NEWER:
        end = newer.days[-1] if newer.days else "no day"
        raise ValueError(f"the newer prices end on {end}: they are not complete")
    # the fingerprint is checked before the record opens, so a changed idea writes no opened line
    chosen = locked[-1]
    digest = fingerprint(
        card["strategy"], chosen["settings"], card["shares"], card["kind"]
    )
    if digest != chosen["fingerprint"]:
        reason = f"changed after it was locked: {card['strategy']} is not the file that was locked"
        _refuse(home, name, today, reason)
    before = len({event["idea"] for event in events if event["event"] == "opened"})
    the_limit = limit(before)
    record.add(home, name, "opened", today, limit=the_limit, opened_before=before)
    return _final_test(home, name, card, chosen["settings"], newer, the_limit, today)


def _final_test(home, name, card, settings, newer, the_limit, today):
    strategy = load(card["strategy"])
    result = run(strategy, newer, settings, first=FIRST_NEWER)
    file = f"ideas/{name}/final.json"
    text = json.dumps(result.to_dict(), indent=2) + "\n"
    pathlib.Path(home, file).write_bytes(text.encode("utf8"))
    if card["kind"] == "pairs":
        judgment = judgment_of(result, newer)
        got = pairs_verdict(judgment, the_limit)
        return record.add(
            home,
            name,
            "verdict",
            today,
            verdict=got,
            trades=judgment.pairs,
            profit=str(judgment.profit),
            profit_costs_doubled=str(judgment.profit_costs_doubled),
            luck=judgment.luck,
            limit=the_limit,
            file=file,
        )
    above = above_holding(result, newer)
    chance = luck(above.daily)
    got = verdict(
        len(result.trades), above.profit, above.profit_costs_doubled, chance, the_limit
    )
    return record.add(
        home,
        name,
        "verdict",
        today,
        verdict=got,
        trades=len(result.trades),
        above_holding=str(above.profit),
        above_holding_costs_doubled=str(above.profit_costs_doubled),
        holding=str(above.holding.profit),
        luck=chance,
        limit=the_limit,
        file=file,
    )


def ideas(home):
    """One line for each idea of the record, in the order proposed: its state and its tries."""
    events = _open(home)
    names = []
    for event in events:
        if event["idea"] not in names:
            names.append(event["idea"])
    lines = []
    for name in names:
        mine = [event for event in events if event["idea"] == name]
        tries = len(_tries(mine))
        lines.append(f"{name}: {state(mine)}, tries: {tries}")
    return lines


def state(mine):
    """An idea's state from its events: its last event's, then ", stopped" when it was stopped."""
    before = [event for event in mine if event["event"] != "stopped"]
    shown = _state(before[-1])
    if any(event["event"] == "stopped" for event in mine):
        return f"{shown}, stopped"
    return shown


def _state(event):
    kind = event["event"]
    if kind == "try":
        return event["outcome"]
    if kind == "refused":
        return f"refused: {event['reason']}"
    if kind == "opened":
        return "opened, no verdict"
    if kind == "verdict":
        return event["verdict"]
    return kind
