"""The page that shows the ideas of a home, answering this computer only and only GET."""

import html
import http.server
import json
import pathlib

from app import ideas, record

ADDRESS = "127.0.0.1"
PORT = 8765
REASON = "this page answers this computer only"
HEAD = '<!doctype html>\n<meta charset="utf-8">\n<title>ideas</title>\n'


class _Server(http.server.ThreadingHTTPServer):
    def __init__(self, home, port):
        self.home = pathlib.Path(home)
        super().__init__((ADDRESS, port), _Handler)


def server(home, port=PORT):
    """The page's server, bound to this computer's address and not yet serving."""
    return _Server(home, port)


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
        self._send(404, "text/plain", "not found")

    def _page(self, events):
        """The list of the record's ideas, or the note of a home with no ideas yet."""
        if not events:
            note = "no ideas yet"
            return f"{HEAD}<p>{note}</p>\n"
        shown = [_idea(self.server.home, name, events) for name in _names(events)]
        return (
            HEAD
            + f"<p>{_count(shown)}</p>\n"
            + "<table>\n"
            + "<tr><th>idea</th><th>kind</th><th>state</th><th>tries</th><th>verdict</th></tr>\n"
            + "".join(_row(idea) for idea in shown)
            + "</table>\n"
        )

    def _send(self, status, kind, text, allow=None):
        data = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        if allow is not None:
            self.send_header("Allow", allow)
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
    card_path = pathlib.Path(home) / "ideas" / name / "card.json"
    card = json.loads(card_path.read_text(encoding="utf8"))
    verdicts = [event["verdict"] for event in mine if event["event"] == "verdict"]
    return {
        "name": name,
        "kind": card["kind"],
        "state": ideas._state(mine[-1]),
        "tries": len(ideas._tries(mine)),
        "verdict": verdicts[-1] if verdicts else "",
        "refused": any(event["event"] == "refused" for event in mine),
    }


def _count(shown):
    """The line that counts the ideas by verdict; not yet tested is no verdict and no refusal."""
    passed = sum(1 for idea in shown if idea["verdict"] == "pass")
    failed = sum(1 for idea in shown if idea["verdict"] == "fail")
    unsure = sum(1 for idea in shown if idea["verdict"] == "not enough evidence")
    refused = sum(1 for idea in shown if idea["refused"])
    untested = sum(1 for idea in shown if not idea["verdict"] and not idea["refused"])
    return (
        f"{len(shown)} ideas: {passed} pass, {failed} fail, {unsure} not enough evidence, "
        f"{refused} refused, {untested} not yet tested"
    )


def _row(idea):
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
