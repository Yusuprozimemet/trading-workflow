"""The page that shows the ideas of a home, answering this computer only: GET, and POST to an idea's two buttons."""

import datetime
import hmac
import html
import http.server
import json
import pathlib
import secrets
import threading
import urllib.parse

from app import (
    buttons,
    by_kind,
    chart_page,
    drawings,
    files,
    ideas,
    parts,
    record,
    style,
    summary,
    trades,
    words,
)

ADDRESS = "127.0.0.1"
PORT = 8765
REASON = "this page answers this computer only"
HEAD = '<!doctype html>\n<meta charset="utf-8">\n<title>ideas</title>\n' + style.BLOCK


class _Server(http.server.ThreadingHTTPServer):
    def __init__(self, home, port, prices):
        self.home = pathlib.Path(home)
        self.prices = prices
        # the token is kept in memory: a server started again has a new one, so an old page's buttons stop working
        self.token = secrets.token_hex(16)
        # one press at a time: two at once would both pass a refusal and write the same line number
        self.lock = threading.Lock()
        super().__init__((ADDRESS, port), _Handler)


def server(home, port=PORT, prices=None):
    """The page's server, bound to this computer's address and not yet serving.

    With prices (a folder), the page draws each test; without them it says so.
    """
    return _Server(home, port, prices)


class _Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self._answer("GET")

    def do_POST(self):
        self._answer("POST")

    def do_PUT(self):
        self._answer("PUT")

    def do_DELETE(self):
        self._answer("DELETE")

    def log_message(self, format, *args):
        """Write nothing: the page is for the person at this computer, not a log."""

    def _answer(self, method):
        # the Host check comes first, so a page reached by another name says nothing
        port = self.server.server_address[1]
        if self.headers.get("Host") != f"{ADDRESS}:{port}":
            return self._send(403, "text/plain", REASON)
        button = buttons.pressed(self.path)
        if method == "POST" and button is not None:
            return self._press(*button)
        if button is not None:
            # a button's address answers POST alone: the 405 names it, not GET
            return self._send(405, "text/plain", "only POST is answered", allow="POST")
        if method != "GET":
            return self._send(405, "text/plain", "only GET is answered", allow="GET")
        # the record is read on every request, so a broken record answers nothing but its error
        try:
            events = record.read(self.server.home)
        except ValueError as error:
            return self._send(500, "text/plain", str(error))
        path = self.path.split("?")[0]
        if path == "/":
            return self._send(200, "text/html", self._page(events))
        prefix = "/idea/"
        if path.startswith(prefix) and path[len(prefix) :] in _names(events):
            try:
                page = _idea_page(
                    self.server.home,
                    path[len(prefix) :],
                    events,
                    self.server.prices is not None,
                    self.server.token,
                )
            except ValueError as error:
                return self._failed(error)
            return self._send(200, "text/html", page)
        if (script := chart_page.script(path)) is not None:
            return self._send(200, "text/javascript", script)
        if (drawn := chart_page.drawn(path)) is not None:
            return self._drawing(events, *drawn)
        self._send(404, "text/plain", "not found")

    def _press(self, name, action):
        """A press to a button: answered only with this page's token and this page's Origin, or none."""
        length = self.headers.get("Content-Length", "")
        size = int(length) if length.isdigit() else 0
        body = self.rfile.read(size).decode("utf-8", "replace")
        tokens = urllib.parse.parse_qs(body).get("token", [""])
        origin = self.headers.get("Origin")
        allowed = f"http://{ADDRESS}:{self.server.server_address[1]}"
        token = tokens[0].encode("utf-8")
        sound = hmac.compare_digest(token, self.server.token.encode("utf-8"))
        if not sound or origin not in (None, allowed):
            return self._send(
                403, "text/plain", "no token of this page, or another site's press"
            )
        with self.server.lock:
            return self._act(name, action)

    def _act(self, name, action):
        """The press's action once the press is sound: the record, the idea, then approve or stop."""
        # the record is read again here, so a broken record answers its error before any press
        try:
            events = record.read(self.server.home)
        except ValueError as error:
            return self._failed(error)
        if name not in _names(events):
            return self._not_found()
        today = datetime.date.today()
        try:
            if action == "approve":
                ideas.approve(self.server.home, name, today)
            else:
                ideas.stop(self.server.home, name, today)
        except ValueError as error:
            return self._send(409, "text/plain", str(error))
        self._send(303, "text/plain", "", location=f"/idea/{name}")

    def _not_found(self):
        return self._send(404, "text/plain", "not found")

    def _failed(self, error):
        return self._send(500, "text/plain", str(error))

    def _drawing(self, events, rest, kind, make, header=None):
        """One test's drawing or data of one share, made by make, or the not-found answer when there is none."""
        parts = rest.split("/")
        if (
            len(parts) != 3
            or self.server.prices is None
            or parts[0] not in _names(events)
        ):
            return self._not_found()
        name, test, share = parts
        tests = _tests([event for event in events if event["idea"] == name])
        if test not in tests:
            return self._not_found()
        try:
            card = files.card(self.server.home, name, shares=True)
        except ValueError as error:
            return self._failed(error)
        if share not in card["shares"]:
            return self._not_found()
        file, settings, last = tests[test]
        try:
            text = make(
                self.server.home,
                self.server.prices,
                card,
                share,
                file,
                settings,
                last,
                test,
            )
        except (ValueError, OSError) as error:
            # a broken or missing file of the test answers its error, as a broken record does
            return self._failed(error)
        if text is None:
            return self._not_found()
        self._send(200, kind, text, header=header)

    def _page(self, events):
        """The list of the record's ideas, or the note of a home with no ideas yet."""
        if not events:
            note = "no ideas yet"
            return f"{HEAD}<p>{note}</p>\n"
        shown = [_idea(self.server.home, name, events) for name in _names(events)]
        return (
            HEAD
            + "<h1>Ideas</h1>\n"
            + f"<p>{_count(shown)}</p>\n"
            + _stopped_line(shown)
            + "<table>\n"
            + "<tr><th>Idea</th><th>Kind</th><th>State</th><th>Tries</th><th>Verdict</th></tr>\n"
            + "".join(parts.row(idea) for idea in shown)
            + "</table>\n"
        )

    def _send(self, status, kind, text, allow=None, location=None, header=None):
        data = text if isinstance(text, bytes) else text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        if allow is not None:
            self.send_header("Allow", allow)
        if location is not None:
            self.send_header("Location", location)
        if header is not None:
            self.send_header("Content-Security-Policy", header)
        self.end_headers()
        self.wfile.write(data)


def _names(events):
    """The ideas of the record, in the order of their first event."""
    names = []
    for event in events:
        if event["idea"] not in names:
            names.append(event["idea"])
    return names


def _idea(home, name, events):
    """What the list shows of one idea: its kind from the card, its state, tries and verdict."""
    mine = [event for event in events if event["idea"] == name]
    try:
        kind = files.card(home, name)["kind"]
    except ValueError:
        kind = ""
    verdicts = [event["verdict"] for event in mine if event["event"] == "verdict"]
    return {
        "name": name,
        "kind": kind,
        "state": ideas.state(mine),
        "tries": len(ideas._tries(mine)),
        "verdict": verdicts[-1] if verdicts else "",
        "refused": any(event["event"] == "refused" for event in mine),
        "stopped": any(event["event"] == "stopped" for event in mine),
    }


def _count(shown):
    """The line that counts the ideas by verdict; not yet tested is no verdict and no refusal."""
    passed = sum(1 for idea in shown if idea["verdict"] == "pass")
    failed = sum(1 for idea in shown if idea["verdict"] == "fail")
    unsure = sum(1 for idea in shown if idea["verdict"] == "not enough evidence")
    refused = sum(1 for idea in shown if idea["refused"])
    untested = sum(1 for idea in shown if not idea["verdict"] and not idea["refused"])
    return (
        f"{len(shown)} idea{'' if len(shown) == 1 else 's'}: {passed} pass, {failed} fail, {unsure} not enough evidence, "
        f"{refused} refused, {untested} not yet tested"
    )


def _stopped_line(shown):
    """The line under the count: how many ideas were stopped; none when none was."""
    n = sum(1 for idea in shown if idea["stopped"])
    if n >= 1:
        return f'<p data-part="stopped">{n} stopped</p>\n'
    return ""


CARD_FIELDS = ("rule", "reason", "pass_mark", "strategy", "settings", "shares")
LOCK_FIELDS = ("day", "try_number", "settings", "fingerprint")


def _idea_page(home, name, events, prices_given, token):
    """One idea's page: its card, whether it is approved, and each step of its record."""
    mine = [event for event in events if event["idea"] == name]
    card = files.card(home, name, shares=prices_given)
    page = [
        HEAD,
        '<p><a href="/">all ideas</a></p>\n',
        f"<h1>{html.escape(name)}</h1>\n",
    ]
    page.append(
        summary.section(mine, card, by_kind.FINAL_FIELDS[by_kind.kind(card)], _text)
    )
    if ideas.state(mine).startswith("proposed"):
        page.append("<p>not yet approved</p>\n")
    page.append(buttons.forms(name, mine, token))
    if not prices_given:
        page.append("<p>no prices given: no charts</p>\n")
    else:
        grid = drawings._grid(name, card, _tests(mine))
        page.append("<h2>Charts</h2>\n" + grid if grid else "")
    page.append(parts.in_words(card, _text))
    page.append("<h2>Behind the numbers</h2>\n")
    page.append(trades.parts(home, mine, by_kind.kind(card)))
    if prices_given:
        page.append(drawings._charts(name, card, _tests(mine)))
    page.append(_details(card, mine))
    return "".join(page)


def _details(card, mine):
    """The record's own texts, unrounded, in titled tables that stay closed until they are opened."""
    kind = by_kind.kind(card)
    labels = by_kind.labels(card)
    return (
        '<details data-part="record-details"><summary>Record details</summary>\n'
        + _table("card", [(field, card.get(field)) for field in CARD_FIELDS])
        + _refused_table(mine)
        + _tries_table(mine, by_kind.TRY_FIELDS[kind], labels)
        + _last_table("lock", "locked", LOCK_FIELDS, mine)
        + _last_table("final", "verdict", by_kind.FINAL_FIELDS[kind], mine, labels)
        + "</details>\n"
    )


def _tests(mine):
    """The idea's tests by name: each try, then the final test once it has a verdict.

    Each holds its record file, the settings it ran with and the last day it saw.
    """
    tests = {}
    for event in mine:
        if event["event"] == "try":
            key = f"try-{event['try_number']}"
            tests[key] = (event["file"], event["settings"], ideas.LAST_OLDER)
    locks = [event for event in mine if event["event"] == "locked"]
    verdicts = [event for event in mine if event["event"] == "verdict"]
    if locks and verdicts:
        tests["final"] = (verdicts[-1]["file"], locks[-1]["settings"], ideas.LAST_NEWER)
    return tests


def _refused_table(mine):
    """The reason of a refusal, if the idea was refused; nothing otherwise."""
    refused = [event for event in mine if event["event"] == "refused"]
    if not refused:
        return ""
    return _table("refused", [("reason", refused[-1].get("reason"))])


def _tries_table(mine, fields, labels):
    """One row per try, in the record's order."""
    rows = "".join(_try_row(event, fields) for event in mine if event["event"] == "try")
    if not rows:
        return ""
    names = "".join(f"<th>{labels[field]}</th>" for field in fields)
    return f"{parts.opening('tries')}<tr>{names}</tr>\n{rows}</table>\n"


def _try_row(event, fields):
    cells = "".join(_cell(field, event.get(field)) for field in fields)
    number = html.escape(str(event.get("try_number")))
    return f'<tr data-try="{number}">{cells}</tr>\n'


def _last_table(part, kind, fields, mine, labels=words.LABELS):
    """The table of the idea's last event of one kind, if it has one; nothing otherwise."""
    found = [event for event in mine if event["event"] == kind]
    if not found:
        return ""
    return _table(part, [(field, found[-1].get(field)) for field in fields], labels)


def _table(part, rows, labels=words.LABELS):
    """A table of one part: a row per field, its value in a cell with the field's name."""
    body = "".join(
        f"<tr><th>{labels[field]}</th>{_cell(field, value)}</tr>\n"
        for field, value in rows
    )
    return f"{parts.opening(part)}{body}</table>\n"


def _cell(field, value):
    """A cell of one field; the text is escaped here, once, and nowhere else."""
    return f'<td data-field="{field}">{html.escape(_text(field, value))}</td>'


def _text(field, value):
    """The text the page shows for a value of the record: never rounded, never parsed."""
    if value is None:
        return ""
    if field == "settings":
        return json.dumps(value, sort_keys=True)
    if field == "fingerprint":
        return value[:12]
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return json.dumps(value)
    return str(value)
