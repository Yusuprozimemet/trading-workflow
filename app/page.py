"""The page that shows the ideas of a home, answering this computer only and only GET."""

import http.server
import pathlib

from app import record

ADDRESS = "127.0.0.1"
PORT = 8765
REASON = "this page answers this computer only"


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
        path = self.path.split("?")[0]
        if path == "/":
            return self._send(200, "text/html", self._page())
        self._send(404, "text/plain", "not found")

    def _page(self):
        # Track A does not read the record's lines; it only checks that the file is there
        if (self.server.home / record.NAME).exists():
            note = "the list of ideas comes in a later track"
        else:
            note = "no ideas yet"
        return (
            "<!doctype html>\n"
            '<meta charset="utf-8">\n'
            "<title>ideas</title>\n"
            f"<p>{note}</p>\n"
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
