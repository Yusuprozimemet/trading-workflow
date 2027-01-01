"""The chart's library is a fixed copy under vendor/, with its licence and notice (Day 14's spec)."""

import hashlib
import os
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


if __name__ == "__main__":
    unittest.main()
