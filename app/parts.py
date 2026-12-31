"""Pieces of the two pages that only turn given values into HTML: a row, a title, an idea in words."""

import html

from app import words

TITLES = {
    "card": "The idea's card",
    "refused": "Refused",
    "tries": "Tries",
    "lock": "The locked try",
    "final": "Final test",
}


def row(idea):
    """One row of the table; every text from the card or the record is escaped."""
    name = html.escape(idea["name"])
    return (
        f'<tr data-idea="{name}">'
        f'<td data-field="name"><a href="/idea/{name}">{name}</a></td>'
        f'<td data-field="kind">{html.escape(idea["kind"])}</td>'
        f'<td data-field="state">{html.escape(idea["state"])}</td>'
        f'<td data-field="tries">{idea["tries"]}</td>'
        f'<td data-field="verdict">{html.escape(idea["verdict"])}</td>'
        "</tr>\n"
    )


def opening(part):
    """The start of a part's table, with its title."""
    return f'<table data-part="{part}">\n<caption>{TITLES[part]}</caption>\n'


def in_words(card, text):
    """The idea's rule and reason as text, for a reader who opens nothing; text is the page's own text of a field."""
    said = [(field, card.get(field)) for field in ("rule", "reason")]
    return "<h2>The idea</h2>\n" + "".join(
        f'<p><span class="label">{words.LABELS[field]}</span>{html.escape(text(field, value))}</p>\n'
        for field, value in said
        if value
    )
