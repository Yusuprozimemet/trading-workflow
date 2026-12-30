"""Fetch the daily closes of some shares from Alpaca and write one CSV file a share.

Nothing is written until every page has arrived, so a failed download changes no file.
"""

import datetime
import decimal
import json
import os
import pathlib
import urllib.error
import urllib.parse
import urllib.request

from app.prices import check
from app.shares import TWENTY

ALPACA = "https://data.alpaca.markets/v2/stocks/bars"
FIRST = datetime.date(2016, 1, 1)
ROOT = pathlib.Path(__file__).resolve().parent.parent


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


def _inside(path):
    """Whether path is the repository's folder or one in it, after links and .. are followed."""
    p = os.path.normcase(str(pathlib.Path(path).resolve()))
    r = os.path.normcase(str(ROOT))
    return p == r or p.startswith(r + os.sep)


def refusal(out, key_file, end, today=None):
    """Why the download must not run, as the text to print; None when it may run.

    Reads no file and asks nothing: the key is not opened before this has said yes.
    """
    if today is None:
        today = datetime.date.today()
    if _inside(out):
        return f"{out} is inside the repository: real prices stay outside it"
    if _inside(key_file):
        return f"{key_file} is inside the repository: the key stays outside it"
    if end >= today:
        return f"--end {end} has not passed yet: download after it"
    return None


def download(out, end, source, shares=TWENTY, feed=None):
    """Write one file a share that has rows, and the report beside them.

    The report, download-report.txt, is also returned as its lines.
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
    chosen = feed or "Alpaca's choice"
    first = (
        f"asked: {len(shares)} shares, {FIRST} to {end}, corrected for splits, "
        f"dividends and spin-offs (all), feed: {chosen}"
    )
    report = [first]
    for share in written:
        days = sorted(closes[share])
        report.append(f"{share}: {len(days)} days, {days[0]} to {days[-1]}")
    problems = [f"{share}: no prices" for share in shares if share not in written]
    # with no file written, check would name the folder: the lines above say it
    if written:
        problems += check(out)
    report += problems or ["no gaps"]
    (out / "download-report.txt").write_bytes(
        ("\n".join(report) + "\n").encode("utf-8")
    )
    return report


def _cents(close):
    cents = decimal.Decimal("0.01")
    return decimal.Decimal(str(close)).quantize(cents, rounding=decimal.ROUND_HALF_UP)
