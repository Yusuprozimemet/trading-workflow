"""Day 03, C03.13, and Day 08, C08.13 and C08.16: the app and the strategies name no order address.

The test reads the files as text and never loads them, so it needs nothing
but the standard library.
"""

import pathlib
import re
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent

URL_HOST = re.compile(r"[a-z][a-z0-9+.-]*://([^/:'\"\s)#?{}]+)")
BARE_NAME = re.compile(r"[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|net|org|markets)\b")
IPV4 = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
ALLOWED = {"data.alpaca.markets", "127.0.0.1"}
HELD = ("paper-api", "/orders")
# the one address every SVG must name: it says what the file is and fetches nothing
SVG_NAMESPACE = 'xmlns="http://www.w3.org/2000/svg"'


def addresses(text):
    names = {match.group(1) for match in URL_HOST.finditer(text)}
    names.update(match.group(0) for match in BARE_NAME.finditer(text))
    names.update(match.group(0) for match in IPV4.finditer(text))
    return names - ALLOWED


def found(root):
    # Each problem is one line of text, so a failing test names the file and what it holds.
    problems = set()
    for folder in ("app", "strategies"):
        base = root / folder
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if not path.is_file() or "__pycache__" in path.relative_to(root).parts:
                continue
            rel = path.relative_to(root).as_posix()
            text = path.read_bytes().decode("utf-8", errors="replace").lower()
            text = text.replace(SVG_NAMESPACE, "")
            for name in addresses(text):
                problems.add(f"{rel}: names {name}")
            for word in HELD:
                if word in text:
                    problems.add(f"{rel}: holds {word}")
    return sorted(problems)


class NoOrdersTest(unittest.TestCase):
    def test_no_order_address(self):
        problems = found(ROOT)
        # self.fail, not assertEqual: unittest shortens a long list's diff to "[N chars]".
        if problems:
            self.fail("\n".join(problems))

    def test_borders_is_not_an_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "app").mkdir()
            (root / "app" / "chart.py").write_bytes(b"# the borders of the chart\n")
            (root / "app" / "fetch.py").write_bytes(
                b'URL = "https://data.alpaca.markets/v2/stocks/bars?symbols=KO"\n'
                b'TEST = f"http://127.0.0.1:{port}/v2/stocks/bars"\n'
            )
            self.assertEqual(found(root), [])
            (root / "strategies").mkdir()
            (root / "strategies" / "bad.py").write_bytes(
                b"# https://paper-api.alpaca.markets/v2/orders\n"
            )
            self.assertEqual(
                found(root),
                [
                    "strategies/bad.py: holds /orders",
                    "strategies/bad.py: holds paper-api",
                    "strategies/bad.py: names paper-api.alpaca.markets",
                ],
            )

    def test_the_svg_namespace_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "app").mkdir()
            chart = root / "app" / "chart.py"
            chart.write_bytes(b'<svg xmlns="http://www.w3.org/2000/svg">\n')
            self.assertEqual(found(root), [])
            chart.write_bytes(
                b'<svg xmlns="http://www.w3.org/2000/svg">\n'
                b'<svg xmlns:xlink="http://www.w3.org/1999/xlink">\n'
            )
            self.assertEqual(found(root), ["app/chart.py: names www.w3.org"])


if __name__ == "__main__":
    unittest.main()
