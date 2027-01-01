"""Run one CI shard of the project's tests: `python -m tests.shards <number>`.

SLOW names the tests that need a shard of their own; shard 1 runs every other test, so a new test
runs without being named here. `.github/workflows/tests.yml` runs one job per shard, and
`tests/test_shards.py` checks that together they run each test once. All of them in one process:
`python -m unittest discover -s tests`.
"""

import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
PLANTED = "test_planted.PlantedTest."
PLANTED_PAIRS = "test_planted_pairs.PlantedPairsTest."
PASS_MARK = "test_verdict.TryPassMarkTest."
PASS_MARK_PAIRS = "test_planted_pairs.TryPassMarkPairsTest."
PASS_MARK_TREND = "test_planted_trend.TryPassMarkTrendTest."
PLANTED_TREND = "test_planted_trend.PlantedTrendTest."
SLOW = {
    # the three share the tuned idea's 100 sets, worked out once per process: keep them together
    2: (
        PLANTED + "test_tuned_does_not_pass",
        PLANTED + "test_tuned_counts_27_tries",
        PLANTED + "test_tuning_reaches_the_newer_prices",
    ),
    3: (
        PLANTED + "test_worthless_does_not_pass",
        PLANTED + "test_good_passes",
        # C12.8's one run of 200 trend sets (H12.4)
        PASS_MARK_TREND + "test_the_pass_mark_holds_for_trend",
        # C12.9's worthless and good trend sets; the tuned two run in shard 5 (H12.5)
        PLANTED_TREND + "test_worthless_does_not_pass",
        PLANTED_TREND + "test_good_passes",
    ),
    # these share one run of the 200 sets; C11.10's run is its own (H11.5)
    4: (
        PASS_MARK + "test_worthless_rarely_passes",
        PASS_MARK + "test_good_passes",
        PASS_MARK + "test_counts_add_up",
        PASS_MARK + "test_without_the_limit",
        PASS_MARK + "test_only_dip",
        PASS_MARK_PAIRS + "test_the_pass_mark_holds_for_pairs",
        # these share one run of the 100 sets of each idea, as the planted dip's do (C11.11)
        PLANTED_PAIRS + "test_worthless_does_not_pass",
        PLANTED_PAIRS + "test_tuned_does_not_pass",
        PLANTED_PAIRS + "test_tuned_counts_9_tries",
        PLANTED_PAIRS + "test_good_passes",
    ),
    # the two share the tuned trend idea's 100 sets, worked out once per process (H12.5)
    5: (
        PLANTED_TREND + "test_tuned_does_not_pass",
        PLANTED_TREND + "test_tuning_reaches_the_newer_prices",
    ),
}


def every_test():
    """Every test that discovery finds; a file that does not load is one failing test."""

    def flat(suite):
        for item in suite:
            if isinstance(item, unittest.TestSuite):
                yield from flat(item)
            else:
                yield item

    return list(flat(unittest.TestLoader().discover(str(HERE))))


def part(shard, tests):
    """The tests of one shard."""
    if shard == 1:
        named = {name for names in SLOW.values() for name in names}
        return [test for test in tests if test.id() not in named]
    return [test for test in tests if test.id() in SLOW[shard]]


def main(argv):
    if len(argv) != 1 or argv[0] not in [str(n) for n in (1, *SLOW)]:
        print(f"usage: python -m tests.shards <1 to {1 + len(SLOW)}>", file=sys.stderr)
        return 2
    tests = part(int(argv[0]), every_test())
    if not tests:
        print("this shard has no test", file=sys.stderr)
        return 1
    result = unittest.TextTestRunner().run(unittest.TestSuite(tests))
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
