"""Short spec chart-dates: the days under the interactive chart are not cut off, measured in a real browser."""

import json
import unittest
from unittest import mock

from tests import test_browser, test_chart_data, test_chart_page, test_figure

# written into the page by the test alone: how far each drawn part of the chart passes the chart's box
PROBE = """<pre data-part="probe"></pre>
<script>
setTimeout(() => {
  const box = document.getElementById("chart").getBoundingClientRect();
  const parts = [...document.querySelectorAll("#chart canvas")].map((c) => c.getBoundingClientRect());
  document.querySelector('[data-part="probe"]').textContent = JSON.stringify({
    parts: parts.length,
    above: Math.max(...parts.map((p) => box.top - p.top)),
    below: Math.max(...parts.map((p) => p.bottom - box.bottom)),
    right: Math.max(...parts.map((p) => p.right - box.right)),
  });
}, 2000);
</script>
"""
MEASURED = r'<pre data-part="probe"[^>]*>(.*?)</pre>'


def _measured(test, browser, port, path):
    # the page with the probe in it, and its policy letting that one script run
    import app.chart_page

    real, header = app.chart_page.page, app.chart_page.HEADER
    open_header = header.replace("script-src ", "script-src 'unsafe-inline' ")
    test.assertNotEqual(open_header, header, "the policy was not opened for the probe")
    with (
        mock.patch("app.chart_page.HEADER", open_header),
        mock.patch("app.chart_page.page", side_effect=lambda *a: real(*a) + PROBE),
    ):
        dumped = test_browser._open(test, browser, path, port)
    text = test_browser._part(dumped, MEASURED)
    test.assertTrue(text, "the probe measured nothing")
    return json.loads(text)


class ChartDatesTest(unittest.TestCase):
    def test_the_days_are_not_cut_off(self):
        """S-chart-dates.1: every part of the chart, the days under it too, lies inside the chart's box."""
        browser = test_browser._browser(self)
        import app.prices

        _tmp, home, folder = test_chart_data._home(self)
        pairs_home, pairs_folder = test_browser._pairs_home(self)
        pairs_path = f"/chart/pairs-idea/final/{next(iter(app.prices.SHARES))}"
        pages = (
            # first: a border left on its cells passes the box at any window height
            ("two panes", pairs_home, pairs_folder, pairs_path),
            ("one pane", home, folder, test_chart_page.PAGE),
        )
        for label, its_home, its_folder, path in pages:
            port = test_figure._serve(self, str(its_home), str(its_folder))
            got = _measured(self, browser, port, path)
            self.assertGreater(got["parts"], 0, f"{label}: nothing is drawn")
            for side in ("above", "below", "right"):
                # no number in the message: it follows the window's height, which each system sets
                self.assertTrue(
                    got[side] < 0.01, f"{label}: the chart is cut off {side}"
                )


if __name__ == "__main__":
    unittest.main()
