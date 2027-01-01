"""The chart's library is a fixed copy under vendor/, with its licence and notice (Day 14's spec)."""

import hashlib
import http.client
import os
import pathlib
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "vendor", "lightweight-charts")
SCRIPT = "lightweight-charts.standalone.production.js"
SHA256 = "c46c8cf0ece6dbb2c827220ac3c4f530b839766b3f87ec604c6e4a4587f48cbd"


class LibraryTest(unittest.TestCase):
    def test_the_fixed_copy(self):
        self.assertTrue(os.path.isdir(FOLDER), "there is no vendor/lightweight-charts/")
        self.assertEqual(sorted(os.listdir(FOLDER)), ["LICENSE", "NOTICE", SCRIPT])
        with open(os.path.join(FOLDER, SCRIPT), "rb") as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), SHA256)
        with open(os.path.join(FOLDER, "NOTICE"), encoding="utf-8") as f:
            notice = f.read()
        self.assertTrue("TradingView" in notice, "NOTICE does not name TradingView")
        with open(os.path.join(FOLDER, "LICENSE"), encoding="utf-8") as f:
            licence = f.read()
        self.assertTrue(
            "Apache License" in licence, "LICENSE is not the Apache License"
        )
        self.assertTrue("Version 2.0" in licence, "LICENSE is not version 2.0")


class ScriptsTest(unittest.TestCase):
    def test_the_two_scripts(self):
        """C14.2: each script answers 200 with the type of a script and the bytes of its file."""
        from tests import test_figure

        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        home = os.path.join(d.name, "home")
        os.mkdir(home)
        port = test_figure._serve(self, home)
        for name, file in (
            ("lightweight-charts.js", os.path.join(FOLDER, SCRIPT)),
            ("draw.js", os.path.join(ROOT, "app", "draw.js")),
        ):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
            conn.request(
                "GET", f"/script/{name}", headers={"Host": f"127.0.0.1:{port}"}
            )
            response = conn.getresponse()
            body = response.read()
            kind = response.getheader("Content-Type", "").split(";")[0]
            conn.close()
            self.assertEqual(response.status, 200, f"{name} did not answer 200")
            self.assertEqual(kind, "text/javascript", f"{name} is not text/javascript")
            self.assertTrue(
                body == pathlib.Path(file).read_bytes(),
                f"{name} is not its file's bytes",
            )


if __name__ == "__main__":
    unittest.main()
