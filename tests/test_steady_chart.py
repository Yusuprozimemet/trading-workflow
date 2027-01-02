"""Short spec steady-chart: the text above the interactive chart never moves it, measured in a real browser."""

import unittest
from unittest import mock

from tests import test_browser, test_chart_dates, test_figure

# written into the page by the test alone: where the chart stands under no text, one line and a long text,
# and how much of the long text is out of sight
PROBE = """<pre data-part="probe"></pre>
<script>
setTimeout(() => {
  const reading = document.querySelector('[data-part="reading"]');
  const top = (text) => {
    reading.textContent = text;
    return document.getElementById("chart").getBoundingClientRect().top;
  };
  const tops = [top(""), top("2026-12-31"), top("price 155.76 ".repeat(20))];
  document.querySelector('[data-part="probe"]').textContent = JSON.stringify({
    moved: Math.max(...tops) - Math.min(...tops),
    hidden: reading.scrollHeight - reading.clientHeight,
  });
}, 2000);
</script>
"""


class SteadyChartTest(unittest.TestCase):
    def test_the_text_does_not_move_the_chart(self):
        """S-steady-chart.1: the chart stands still whatever the length of the text above it, all of it in sight."""
        browser = test_browser._browser(self)
        import app.prices

        home, folder = test_browser._pairs_home(self)
        port = test_figure._serve(self, str(home), str(folder))
        path = f"/chart/pairs-idea/final/{next(iter(app.prices.SHARES))}"
        with mock.patch.object(test_chart_dates, "PROBE", PROBE):
            got = test_chart_dates._measured(self, browser, port, path)
        self.assertTrue(got["moved"] < 0.01, "the text above the chart moves it")
        self.assertTrue(got["hidden"] <= 0, "a part of the text is out of sight")


if __name__ == "__main__":
    unittest.main()
