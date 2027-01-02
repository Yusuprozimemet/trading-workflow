"""Day 14: app/draw.js draws the chart's data in a real browser (C14.12)."""

import datetime
import decimal
import html
import json
import os
import pathlib
import re
import shutil
import signal
import subprocess
import tempfile
import unittest
from unittest import mock

from tests import test_chart, test_chart_data, test_chart_page, test_figure

ROOT = test_chart.ROOT
DRAWN = r'<pre data-part="drawn"[^>]*>(.*?)</pre>'
READING = r'<p data-part="reading"[^>]*>(.*?)</p>'
CREDIT = r'<p data-part="credit"[^>]*>.*?</p>'
INSTALLED = (
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
)


def _pairs_home(test):
    # the pairs idea run through the whole record, as test_panel's drawing test makes it; cleaned up by the test
    import app.ideas
    import app.pair_prices
    import app.prices
    import app.strategy

    tmp = tempfile.TemporaryDirectory()
    test.addCleanup(tmp.cleanup)
    tmp_path = pathlib.Path(tmp.name)
    home = tmp_path / "home"
    home.mkdir()
    folder = tmp_path / "prices"
    strategy = ROOT / "strategies" / "pairs.py"
    card = {
        "name": "pairs-idea",
        "kind": "pairs",
        "rule": "trade the gap back",
        "reason": "an invented reason",
        "strategy": str(strategy),
        "settings": app.strategy.load(strategy).settings,
        "shares": list(app.prices.SHARES),
    }
    card_file = tmp_path / "pairs-idea.json"
    card_file.write_bytes(json.dumps(card).encode("utf8"))
    today = datetime.date(2026, 12, 30)
    p = app.pair_prices.invent_pairs(5000, "good")
    app.ideas.propose(home, card_file, today)
    app.ideas.approve(home, "pairs-idea", today)
    app.ideas.try_older(home, "pairs-idea", p, today)
    app.ideas.lock(home, "pairs-idea", p, today)
    app.ideas.final(home, "pairs-idea", p, today)
    app.prices.save(p, folder)
    return home, folder


def _browser(test):
    # a Chromium-family browser on the path, else one of the Windows install folders; none skips, or fails in CI
    for name in ("google-chrome", "chromium", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    for path in INSTALLED:
        if os.path.exists(path):
            return path
    if os.environ.get("CI"):
        test.fail("no browser was found")
    test.skipTest("no browser was found")


def _open(test, browser, path, port):
    # the page as the browser dumps it after its scripts ran; a browser that dumps no page fails here
    profile = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
    test.addCleanup(profile.cleanup)
    command = [
        browser,
        "--headless",
        "--disable-gpu",
        "--no-first-run",
        "--window-size=1600,900",
        "--virtual-time-budget=8000",
        "--dump-dom",
        f"--user-data-dir={profile.name}",
        "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
        f"http://127.0.0.1:{port}{path}",
    ]
    posix = os.name == "posix"
    proc = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=posix,
    )
    try:
        out, _ = proc.communicate(timeout=60)
    except subprocess.TimeoutExpired:
        # a Chrome child keeps the pipe open after its parent dies: kill the whole tree
        if posix:
            os.killpg(proc.pid, signal.SIGKILL)
        else:
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                check=False,
                capture_output=True,
            )
        try:
            proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            pass
        test.fail("the browser did not finish in 60 seconds")
    dumped = out.decode("utf-8", errors="replace")
    if proc.returncode != 0 or 'data-part="drawn"' not in dumped:
        test.fail("the browser dumped no page")
    return dumped


def _part(dumped, pattern):
    # the text of one part of the dumped page, unescaped; empty when the part is absent
    match = re.search(pattern, dumped, re.DOTALL)
    return html.unescape(match.group(1)) if match else ""


def _drawn_of(test, dumped):
    # what the script wrote into the drawn part: empty means it drew nothing at all
    text = _part(dumped, DRAWN)
    if not text:
        test.fail("drawn is empty")
    try:
        drawn = json.loads(text)
    except ValueError:
        test.fail("drawn is not JSON")
    for key in ("panes", "marks", "lines", "size", "window"):
        test.assertTrue(key in drawn, f"drawn has no {key}")
    return drawn


def _fixed(value, precision):
    # a number written to its precision as JavaScript's toFixed writes it: ties go away from zero
    digits = decimal.Decimal(1).scaleb(-precision)
    rounded = decimal.Decimal(value).quantize(digits, rounding=decimal.ROUND_HALF_UP)
    return str(rounded)


def _want_line(line):
    # what the library should report for one series: its count of values, and the first and last of them
    values = [point["value"] for point in line["points"] if "value" in point]
    return {
        "name": line["name"],
        "color": line["color"],
        "values": len(values),
        "first": values[0] if values else None,
        "last": values[-1] if values else None,
    }


def _check_drawing(test, browser, port, path, panes, label):
    # the page's data as the script drew it: panes, marks, every series, the size and the reading
    dumped = _open(test, browser, path, port)
    drawn = _drawn_of(test, dumped)
    status, _kind, body = test_chart._get(port, path + ".json")
    test.assertEqual(status, 200, f"{label}: the data did not answer 200")
    data = json.loads(body)
    test.assertEqual(drawn["panes"], panes, f"{label}: the panes are not as drawn")
    want_marks = [str(mark["trade"]) for mark in data["marks"]]
    test.assertTrue(drawn["marks"] == want_marks, f"{label}: the marks are not drawn")
    want_lines = [_want_line(line) for line in data["lines"] + data["panel"]]
    test.assertEqual(len(drawn["lines"]), len(want_lines), f"{label}: lines missing")
    for got, want in zip(drawn["lines"], want_lines):
        test.assertTrue(got == want, f"{label}: a line is not drawn as its data")
    test.assertEqual(len(drawn["size"]), 2, f"{label}: the size is not two numbers")
    test.assertEqual(len(drawn["window"]), 2, f"{label}: the window is not two numbers")
    size, window = drawn["size"], drawn["window"]
    test.assertTrue(size[0] >= window[0] - 64, f"{label}: the chart is too narrow")
    test.assertTrue(size[1] >= 0.74 * window[1], f"{label}: the chart is too short")
    _check_reading(test, label, _part(dumped, READING), data)
    _check_credit(test, label, dumped)
    return drawn


def _check_reading(test, label, reading, data):
    # the reading names the last day, then each line's value that day, at its precision
    test.assertTrue(data["lines"] and data["lines"][0]["points"], f"{label}: no data")
    last_day = data["lines"][0]["points"][-1]["time"]
    parts = reading.split(" · ")
    test.assertTrue(parts[0] == last_day, f"{label}: the reading is not the last day")
    for line in data["lines"] + data["panel"]:
        last = line["points"][-1]
        if "value" in last:
            text = f"{line['name']} {_fixed(last['value'], line['precision'])}"
            test.assertTrue(
                text in parts, f"{label}: a line is missing from the reading"
            )


def _check_credit(test, label, dumped):
    # the credit holds the library's notice; outside it, no link goes to TradingView
    credit = re.search(CREDIT, dumped, re.DOTALL)
    test.assertTrue(credit, f"{label}: no credit")
    test.assertTrue(
        re.search(r'href="[^"]*tradingview', credit.group(0), re.IGNORECASE),
        f"{label}: the credit has no link",
    )
    rest = re.sub(CREDIT, "", dumped, flags=re.DOTALL)
    hrefs = re.findall(r'href="([^"]*)"', rest)
    test.assertFalse(
        any("tradingview" in href.lower() for href in hrefs),
        f"{label}: a link to TradingView outside the credit",
    )


def _check_trade_link(test, browser, port, path, number, side_wanted):
    # the link to a trade shows that trade's sentence, the one the list's row gives
    _status, _kind, body = test_chart._get(port, path)
    rows = test_chart_page._rows(body)
    test.assertTrue(len(rows) >= number, f"the list has fewer than {number} rows")
    test.assertTrue(len(rows[number - 1]) == 6, "a row of the list has not six cells")
    _number, side, entry_day, entry_close, exit_day, exit_close = rows[number - 1]
    test.assertEqual(side, side_wanted, f"trade {number} is not {side_wanted}")
    test.assertTrue(side in ("long", "short"), "a trade is neither long nor short")
    entry, exit_ = ("bought", "sold") if side == "long" else ("sold", "bought")
    want = (
        f"trade {number}: entry {entry_day} {entry} at {entry_close}, "
        f"exit {exit_day} {exit_} at {exit_close}"
    )
    dumped = _open(test, browser, f"{path}#trade-{number}", port)
    test.assertTrue(
        _part(dumped, READING) == want, "the trade's reading is not its sentence"
    )


def _check_wrong_address(test, browser, port):
    # a page whose data is not where the script looks: the script says so and draws nothing
    import app.chart_page

    real = app.chart_page.page
    changed = []

    def wrong(*args, **kwargs):
        text = real(*args, **kwargs)
        moved = text.replace('data-source="/chart/', 'data-source="/chart-none/')
        changed.append(moved != text)
        return moved

    with mock.patch("app.chart_page.page", side_effect=wrong):
        dumped = _open(test, browser, test_chart_page.PAGE, port)
    test.assertTrue(
        changed and all(changed), "the wrong address did not change the page"
    )
    test.assertTrue(_part(dumped, DRAWN) == "", "a chart with no data was drawn")
    reading = _part(dumped, READING)
    test.assertTrue(
        reading == "the chart could not be drawn", "no notice for missing data"
    )


class BrowserTest(unittest.TestCase):
    def test_the_library_draws_the_data(self):
        """C14.12 and C15.11: a browser draws each page's data, its trades' marks and links, and says so when it cannot; BBRSI's page has two parts, the RSI in the second."""
        browser = _browser(self)
        import app.prices

        _tmp, home, folder = test_chart_data._home(self)
        port = test_figure._serve(self, str(home), str(folder))
        pairs_home, pairs_folder = _pairs_home(self)
        pairs_port = test_figure._serve(self, str(pairs_home), str(pairs_folder))
        pairs_share = next(iter(app.prices.SHARES))
        pairs_path = f"/chart/pairs-idea/final/{pairs_share}"
        drawn = _check_drawing(self, browser, port, test_chart_page.PAGE, 2, "BBRSI")
        self.assertTrue(
            drawn.get("names", [])[1:] == [["rsi"]],
            "BBRSI: the RSI is not in the second part",
        )
        _check_drawing(self, browser, pairs_port, pairs_path, 2, "pairs")
        _check_trade_link(self, browser, port, test_chart_page.PAGE, 2, "long")
        # the pair's first trade is a short sale: its entry sells
        _check_trade_link(self, browser, pairs_port, pairs_path, 1, "short")
        _check_wrong_address(self, browser, port)


if __name__ == "__main__":
    unittest.main()
