"""Day 09, C09.1, C09.3 and C09.4: the style block on every page, and the summary of an idea's page."""

import html.parser
import importlib
import tempfile
import unittest

from app import record
from tests import test_page

TAGS = ("<h1", "<p", "<table", "<section", "<div", "<form", "<ul", "<details")
COLOURED = (".good", ".bad", ".plain", ".card ", ".label ", ".value ")
CLASSES = {
    "good-dip": "good",
    "kept-dip": "good",
    "odd-dip": "bad",
    "weak-dip": "bad",
    "calm-dip": "plain",
    "slow-dip": "plain",
    "late-dip": "plain",
    "firm-dip": "plain",
}
FINAL = [
    "verdict",
    "trades",
    "above_holding",
    "above_holding_costs_doubled",
    "holding",
    "luck",
    "limit",
]


class _SummaryParser(html.parser.HTMLParser):
    """Collects the summary of an idea's page: its state, its cards, its settings and its texts."""

    def __init__(self):
        super().__init__()
        self.seen = False
        self.inside = False
        self.state = None
        self.cards = []
        self.settings = []
        self.texts = []
        self.card = None
        self.reading = None
        self.buffer = ""
        self.in_dt = False
        self.dt = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "section" and attrs.get("data-part") == "summary":
            self.seen = self.inside = True
        if not self.inside:
            return
        if tag == "dt":
            self.in_dt = True
        if tag == "div" and attrs.get("class") == "card":
            self.card = {
                "field": attrs.get("data-field"),
                "record": attrs.get("data-record"),
            }
        if tag == "p" and attrs.get("data-part") == "state":
            self._read(("state", tag, attrs.get("class")))
        if tag == "span" and attrs.get("class") in ("label", "value"):
            self._read((attrs["class"], tag, None))
        if tag in ("dt", "dd"):
            self._read((tag, tag, None))

    def _read(self, reading):
        self.reading = reading
        self.buffer = ""

    def handle_endtag(self, tag):
        if tag == "section":
            self.inside = False
        if not self.inside:
            return
        if self.reading is not None and self.reading[1] == tag:
            kind, _, extra = self.reading
            text = self.buffer.strip()
            self.reading = None
            if kind == "state":
                self.state = (extra, text)
            elif kind == "dt":
                self.dt = text
            elif kind == "dd":
                self.settings.append((self.dt, text))
            else:
                self.card[kind] = text
        if tag == "dt":
            self.in_dt = False
        if tag == "div" and self.card is not None:
            self.cards.append(self.card)
            self.card = None

    def handle_data(self, data):
        if not self.inside:
            return
        self.texts.append((data, self.in_dt))
        if self.reading is not None:
            self.buffer += data


def _summary(body):
    """The summary of a page as its parser, and whether the page holds one at all."""
    parser = _SummaryParser()
    parser.feed(body)
    return parser, parser.seen


def _add_idea(folder, name, verdict):
    """An idea of Day 7's kind, from its proposal to its verdict, with invented values."""
    digest = test_page._one_card(folder, name, f"an invented reason for {name}")
    record.add(folder, name, "proposed", "2026-01-05", card_sha256=digest)
    record.add(folder, name, "approved", "2026-01-06")
    record.add(
        folder,
        name,
        "try",
        "2026-01-07",
        try_number=1,
        settings={"days": 3},
        trades=35,
        above_holding="793.12",
        outcome="good enough",
    )
    record.add(
        folder,
        name,
        "locked",
        "2026-01-08",
        try_number=1,
        settings={"days": 3},
        fingerprint="cd" * 32,
    )
    record.add(folder, name, "opened", "2026-01-09", limit=0.05, opened_before=False)
    record.add(
        folder,
        name,
        "verdict",
        "2026-01-09",
        verdict=verdict,
        trades=31,
        above_holding="512.4000",
        above_holding_costs_doubled="401.3300",
        holding="1200.5000",
        luck=0.0123,
        limit=0.05,
        file=f"ideas/{name}/final.json",
    )


class StyleTest(unittest.TestCase):
    def test_one_block_and_nothing_from_outside(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, _ = test_page._six_ideas(tmp)
            s = test_page._start(self, home)
            port = s.server_address[1]
            host = f"127.0.0.1:{port}"
            pages = [("the list", "/")]
            pages += [
                (f"idea page {name}", f"/idea/{name}") for name in test_page.NAMES
            ]
            for page, path in pages:
                status, body = test_page._ask(port, "GET", path, host)
                self.assertEqual(status, 200, f"{page} answers {status}")
                self.assertTrue("<style" in body, f"{page} holds no <style")
                self.assertEqual(
                    body.count("<style"), 1, f"{page} does not hold one <style"
                )
                start = body.index("<style")
                found = [body.index(tag) for tag in TAGS if tag in body]
                self.assertTrue(
                    all(start < at for at in found),
                    f"{page} shows an element before its <style",
                )
                lowered = body.lower()
                for word in ("<link", "@import", "url("):
                    self.assertNotIn(
                        word, lowered, f"{page} brings {word} from outside"
                    )
                end = body.find("</style>")
                self.assertTrue(start < end, f"{page} has no </style> after its <style")
                block = body[start:end]
                for name in COLOURED:
                    self.assertIn(name, block, f"{page}'s style block has no {name}")


class SummaryTest(unittest.TestCase):
    def test_cards_match_the_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, _ = test_page._six_ideas(tmp)
            s = test_page._start(self, home)
            port = s.server_address[1]
            status, body = test_page._ask(
                port, "GET", "/idea/good-dip", f"127.0.0.1:{port}"
            )
            self.assertEqual(status, 200, f"the page of good-dip answers {status}")
            summary, seen = _summary(body)
            self.assertTrue(seen, 'idea page good-dip has no data-part="summary"')
            words = importlib.import_module("app.words")
            self.assertEqual([card["field"] for card in summary.cards], FINAL)
            parts = test_page._parts(body)
            self.assertIn("final", parts, 'the page has no data-part="final" table')
            for card in summary.cards:
                field = card["field"]
                self.assertIn(field, parts["final"], f"the final table has no {field}")
                self.assertEqual(
                    card["record"],
                    parts["final"][field],
                    f"the card of {field} differs from the table",
                )
                self.assertEqual(card["label"], words.LABELS[field])
                if field in ("above_holding", "above_holding_costs_doubled", "holding"):
                    shown = words.money(card["record"])
                elif field in ("luck", "limit"):
                    shown = words.chance(card["record"])
                else:
                    shown = card["record"]
                self.assertEqual(card["value"], shown, f"the value of {field} is wrong")
            self.assertEqual(
                [card["value"] for card in summary.cards],
                ["pass", "31", "512.40", "401.33", "1,200.50", "1.2%", "5.0%"],
            )
            loose = [text for text, in_dt in summary.texts if not in_dt]
            self.assertFalse(
                any(char in text for text in loose for char in '_{["'),
                'a text of the summary outside a dt holds _, {, [ or "',
            )

    def test_the_state_and_its_class(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder, _ = test_page._six_ideas(tmp)
            _add_idea(folder, "weak-dip", "fail")
            _add_idea(folder, "kept-dip", "pass")
            record.add(folder, "kept-dip", "stopped", "2026-01-10")
            s = test_page._start(self, folder)
            port = s.server_address[1]
            host = f"127.0.0.1:{port}"
            _, body = test_page._ask(port, "GET", "/", host)
            states = {row["idea"]: row["state"] for row in test_page._rows(body)}
            for name, css in CLASSES.items():
                _, body = test_page._ask(port, "GET", f"/idea/{name}", host)
                summary, _ = _summary(body)
                state = summary.state
                self.assertTrue(
                    state is not None, f'idea page {name} has no data-part="state"'
                )
                self.assertIn(name, states, f"the list has no row for {name}")
                self.assertEqual(
                    state[1], states[name], f"idea page {name} differs from the list"
                )
                self.assertEqual(state[0], css, f"idea page {name} has the wrong class")

    def test_the_last_try(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, _ = test_page._six_ideas(tmp)
            s = test_page._start(self, home)
            port = s.server_address[1]
            host = f"127.0.0.1:{port}"
            _, body = test_page._ask(port, "GET", "/idea/late-dip", host)
            summary, _ = _summary(body)
            self.assertTrue(
                summary.state is not None, 'idea page late-dip has no data-part="state"'
            )
            self.assertEqual(
                [card["field"] for card in summary.cards],
                ["try_number", "trades", "above_holding", "outcome"],
            )
            self.assertEqual(
                [card["value"] for card in summary.cards],
                ["2", "9", "-12.25", "failed"],
            )
            self.assertEqual(summary.settings, [("days", "5")])
            _, body = test_page._ask(port, "GET", "/idea/firm-dip", host)
            summary, seen = _summary(body)
            self.assertTrue(seen, 'idea page firm-dip has no data-part="summary"')
            self.assertEqual(summary.settings, [("days", "4")])
            _, body = test_page._ask(port, "GET", "/idea/calm-dip", host)
            summary, seen = _summary(body)
            self.assertTrue(seen, 'idea page calm-dip has no data-part="summary"')
            self.assertEqual(summary.cards, [])
            self.assertEqual(summary.settings, [("days", "3")])
            self.assertIn('<p class="shares">AAA, BBB</p>', body)

    def test_a_try_with_little_in_it(self):
        # Day 7's quiet-dip: no shares or settings on its card, a try with no trades or settings
        with tempfile.TemporaryDirectory() as tmp:
            home = test_page._home_with_an_idea(tmp)
            s = test_page._start(self, home)
            port = s.server_address[1]
            status, body = test_page._ask(
                port, "GET", "/idea/quiet-dip", f"127.0.0.1:{port}"
            )
            self.assertEqual(status, 200, f"idea page quiet-dip answers {status}")
            summary, seen = _summary(body)
            self.assertTrue(seen, 'idea page quiet-dip has no data-part="summary"')
            self.assertEqual(
                [card["value"] for card in summary.cards], ["1", "", "793.12", "failed"]
            )
            self.assertEqual(summary.settings, [])
            self.assertNotIn('class="shares"', body)
