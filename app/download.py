"""Fetch the daily closes of some shares from Alpaca and write one CSV file a share.

Nothing is written until every page has arrived, so a failed download changes no file.
"""

import datetime
import decimal
import json
import pathlib
import urllib.error
import urllib.parse
import urllib.request

from app.shares import TWENTY

ALPACA = "https://data.alpaca.markets/v2/stocks/bars"
FIRST = datetime.date(2016, 1, 1)


class SourceError(Exception):
    """A source that could not give its prices; its text is printed as it is."""


def alpaca(key_file, url=None, feed=None):
    key = json.loads(pathlib.Path(key_file).read_bytes())
    headers = {"APCA-API-KEY-ID": key["key_id"], "APCA-API-SECRET-KEY": key["secret"]}

    def source(shares, first, last):
        rows = []
        token = None
        while True:
            query = {
                "symbols": ",".join(shares),
                "timeframe": "1Day",
                "start": f"{first.isoformat()}T00:00:00Z",
                "end": f"{last.isoformat()}T23:59:59Z",
                "adjustment": "all",
                "limit": 10000,
            }
            if feed is not None:
                query["feed"] = feed
            if token is not None:
                query["page_token"] = token
            address = (url or ALPACA) + "?" + urllib.parse.urlencode(query)
            request = urllib.request.Request(address, headers=headers)
            try:
                response = urllib.request.urlopen(request)
            except urllib.error.HTTPError as err:
                response = err  # an answer too: one path for every status
            with response:
                status = response.getcode()
                # The text carries the status only: the key is never printed.
                if status != 200:
                    raise SourceError(f"Alpaca answered {status}") from None
                answer = json.loads(response.read())
            for share, bars in (answer.get("bars") or {}).items():
                rows.extend((share, bar["t"][:10], bar["c"]) for bar in bars)
            token = answer.get("next_page_token")
            if not token:
                return rows

    return source


def download(out, end, source, shares=TWENTY):
    """Write one file a share that has rows, and return the shares written, in order.

    Track C makes it return the report's lines.
    """
    rows = source(list(shares), FIRST, end)
    out = pathlib.Path(out)
    closes = {share: {} for share in shares}
    for share, day, close in rows:
        if share in closes:
            closes[share][str(day)] = close
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for share in shares:
        if not closes[share]:
            continue
        lines = ["day,close"]
        for day in sorted(closes[share]):
            lines.append(f"{day},{_cents(closes[share][day])}")
        (out / f"{share}.csv").write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
        written.append(share)
    return written


def _cents(close):
    cents = decimal.Decimal("0.01")
    return decimal.Decimal(str(close)).quantize(cents, rounding=decimal.ROUND_HALF_UP)
