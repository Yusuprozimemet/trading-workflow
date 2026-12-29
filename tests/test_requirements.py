"""The app needs numpy and nothing else: the standard library and numpy (Day 1's spec)."""

import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class RequirementsTest(unittest.TestCase):
    def test_numpy_is_the_only_package(self):
        with open(os.path.join(ROOT, "requirements.txt"), encoding="utf-8") as f:
            names = [line.split("#")[0].strip() for line in f]
        self.assertEqual([name for name in names if name], ["numpy"])


if __name__ == "__main__":
    unittest.main()
