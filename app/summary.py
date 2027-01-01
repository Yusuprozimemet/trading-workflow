"""The summary of an idea's page: its state, its cards, its settings and its shares."""

import html

from app import by_kind, ideas, words

MONEY = (
    "above_holding",
    "above_holding_costs_doubled",
    "holding",
    "profit",
    "profit_costs_doubled",
)
CHANCE = ("luck", "limit")
UNIT = '<p class="note">Amounts are in the currency of the prices.</p>\n'


def section(mine, card, final_fields, text):
    """The summary's HTML; text is the page's own text of a field of the record."""
    try_fields = by_kind.SUMMARY_TRY_FIELDS[by_kind.kind(card)]
    labels = by_kind.labels(card)
    return (
        '<section data-part="summary">\n'
        + _state(mine)
        + _cards(mine, final_fields, try_fields, labels, text)
        + _settings(mine, card)
        + _shares(card)
        + "</section>\n"
    )


def _state(mine):
    shown = html.escape(ideas.state(mine))
    return f'<p data-part="state" class="{_class(mine)}">{shown}</p>\n'


def _class(mine):
    # the last verdict decides; a refused idea without one is bad, any other plain
    verdicts = [event for event in mine if event["event"] == "verdict"]
    if verdicts:
        return {"pass": "good", "fail": "bad"}.get(verdicts[-1].get("verdict"), "plain")
    if any(event["event"] == "refused" for event in mine):
        return "bad"
    return "plain"


def _cards(mine, final_fields, try_fields, labels, text):
    verdicts = [event for event in mine if event["event"] == "verdict"]
    tries = [event for event in mine if event["event"] == "try"]
    if verdicts:
        last = verdicts[-1]
        rows = [_card(last, field, labels, text) for field in final_fields]
    elif tries:
        last = tries[-1]
        rows = [_card(last, field, labels, text) for field in try_fields]
    else:
        return ""
    return '<div class="cards">\n' + "".join(rows) + f"</div>\n{UNIT}"


def _card(event, field, labels, text):
    # the value is made from the record's own value, never from its text
    raw = event.get(field)
    if raw is None or raw == "":
        record, value = "", ""
    else:
        record = text(field, raw)
        value = _value(field, raw, record)
    return (
        f'<div class="card" data-field="{field}" data-record="{html.escape(record)}">'
        f'<span class="label">{html.escape(labels[field])}</span>'
        f'<span class="value">{html.escape(value)}</span></div>\n'
    )


def _value(field, raw, record):
    if field in MONEY:
        return words.money(raw)
    if field in CHANCE:
        return words.chance(raw)
    return record


def _settings(mine, card):
    # the lock's settings, else the last try's (even when it has none), else the card's
    locks = [event for event in mine if event["event"] == "locked"]
    tries = [event for event in mine if event["event"] == "try"]
    if locks:
        settings = locks[-1].get("settings")
    elif tries:
        settings = tries[-1].get("settings")
    else:
        settings = card.get("settings")
    if not isinstance(settings, dict):
        settings = {}
    rows = "".join(
        f"<dt>{html.escape(key)}</dt><dd>{html.escape(str(value))}</dd>"
        for key, value in settings.items()
    )
    return f'<dl data-part="settings">{rows}</dl>\n'


def _shares(card):
    shares = card.get("shares")
    if not isinstance(shares, list) or not shares:
        return ""
    joined = ", ".join(str(share) for share in shares)
    return f'<p class="shares">{html.escape(joined)}</p>\n'
