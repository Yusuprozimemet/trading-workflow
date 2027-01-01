"""CI splits the project's tests over shards: together they must run every test once."""

import collections
import pathlib
import re
import unittest

from tests import shards

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "tests.yml"


class ShardsTest(unittest.TestCase):
    def test_every_test_runs_in_exactly_one_of_cis_shards(self):
        flow = WORKFLOW.read_text(encoding="utf8")
        self.assertIn("run: python -m tests.shards ${{ matrix.shard }}\n", flow)
        [listed] = re.findall(r"^ +shard: \[([\d, ]+)\]$", flow, re.MULTILINE)
        numbers = [int(n) for n in listed.split(",")]
        tests = shards.every_test()
        runs = collections.Counter(
            test.id() for number in numbers for test in shards.part(number, tests)
        )
        wrong = [t.id().split(".")[-1] for t in tests if runs[t.id()] != 1]
        self.assertEqual(sorted(wrong), [], "tests not run exactly once")

    def test_every_slow_test_named_exists(self):
        found = {test.id() for test in shards.every_test()}
        named = {name for names in shards.SLOW.values() for name in names}
        self.assertEqual(sorted(named - found), [], "named in SLOW, not a test")
