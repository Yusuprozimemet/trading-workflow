// Hands the chart's data to the library and works out no number: the library draws it, the reading says it.
(function () {
  "use strict";
  const box = document.getElementById("chart");
  const reading = document.querySelector('[data-part="reading"]');
  const drawn = document.querySelector('[data-part="drawn"]');

  fetch(box.dataset.source)
    .then((response) => {
      if (!response.ok) throw new Error("the data did not load");
      return response.json();
    })
    .then(draw, () => {
      // only data that does not come says so: an error while drawing is not hidden behind it
      reading.textContent = "the chart could not be drawn";
    });

  function draw(data) {
    const chart = LightweightCharts.createChart(box, {
      autoSize: true,
      layout: {
        background: { type: "solid", color: "#131722" },
        textColor: "#d1d4dc",
        attributionLogo: false,
      },
      grid: {
        vertLines: { color: "#2a2e39" },
        horzLines: { color: "#2a2e39" },
      },
      timeScale: { minBarSpacing: 0.05, rightOffsetPixels: 70 },
    });
    const series = data.lines
      .map((line) => addLine(chart, line, 0))
      .concat(data.panel.map((line) => addLine(chart, line, 1)));
    const markers = LightweightCharts.createSeriesMarkers(
      series[0],
      data.marks.map((m) => ({
        time: m.time,
        position: m.position,
        shape: m.shape,
        color: m.color,
        text: String(m.trade),
      })),
    );
    chart.timeScale().fitContent();

    // the names of each part's lines sit at its top left, and the levels are price lines on the panel's first line
    const names = [nameLines(chart, data.lines, 0)];
    if (data.panel.length) names.push(nameLines(chart, data.panel, 1));
    const levels = levelLines(series[data.lines.length], data.levels || []);

    const readingOf = reader(data);
    const points = data.lines[0].points;
    const lastDay = points[points.length - 1].time;
    reading.textContent = readingOf(lastDay);

    // the library's own numbers go into the drawn part, so a test can compare them with the data
    drawn.textContent = JSON.stringify({
      panes: chart.panes().length,
      marks: markers.markers().map((m) => m.text),
      size: [box.clientWidth, box.clientHeight],
      window: [window.innerWidth, window.innerHeight],
      lines: series.map(described),
      names,
      levels,
    });

    // a trade shown from a link stays on screen until the pointer moves over the chart
    const state = { pinned: false };
    chart.subscribeCrosshairMove((param) => {
      if (param.point) state.pinned = false;
      else if (state.pinned) return;
      reading.textContent = readingOf(param.time || lastDay);
    });
    linkTrades(chart, data, state);
  }

  // a day's reading: its values, then the trades' marks, from the data and never from the library
  function reader(data) {
    const lines = data.lines.concat(data.panel);
    const byTime = lines.map((line) => new Map(line.points.map((p) => [p.time, p])));
    return (day) => {
      const parts = [day];
      lines.forEach((line, i) => {
        const point = byTime[i].get(day);
        if (point && "value" in point) {
          parts.push(`${line.name} ${point.value.toFixed(line.precision)}`);
        }
      });
      data.marks
        .filter((m) => m.time === day)
        .forEach((m) => {
          const side = m.shape === "arrowUp" ? "bought at" : "sold at";
          parts.push(`trade ${m.trade} ${m.kind} ${side} ${m.close}`);
        });
      return parts.join(" · ");
    };
  }

  // the address's #trade-<n> at the start, and every click on a number of the list, show that trade
  function linkTrades(chart, data, state) {
    const points = data.lines[0].points;
    function showTrade(number) {
      const entry = data.marks.find((m) => m.trade === number && m.kind === "entry");
      const exit = data.marks.find((m) => m.trade === number && m.kind === "exit");
      if (!entry || !exit) return;
      const first = points.findIndex((p) => p.time === entry.time);
      const last = points.findIndex((p) => p.time === exit.time);
      reading.scrollIntoView();
      chart.timeScale().setVisibleLogicalRange({ from: first - 20, to: last + 20 });
      const sides = entry.shape === "arrowUp" ? ["bought", "sold"] : ["sold", "bought"];
      reading.textContent =
        `trade ${number}: entry ${entry.time} ${sides[0]} at ${entry.close}, ` +
        `exit ${exit.time} ${sides[1]} at ${exit.close}`;
      state.pinned = true;
    }

    const shown = /^#trade-(\d+)$/.exec(location.hash);
    if (shown) showTrade(Number(shown[1]));
    document.querySelectorAll('table[data-part="trades"] a').forEach((link) => {
      const match = /#trade-(\d+)$/.exec(link.getAttribute("href") || "");
      if (!match) return;
      link.addEventListener("click", (event) => {
        event.preventDefault();
        showTrade(Number(match[1]));
      });
    });
  }

  // a pane's line names, each in its line's colour, by the library's text watermark at its top left
  function nameLines(chart, lines, pane) {
    const texts = lines.map((line) => ({ text: line.name, color: line.color, fontSize: 12 }));
    LightweightCharts.createTextWatermark(chart.panes()[pane], {
      horzAlign: "left",
      vertAlign: "top",
      lines: texts,
    });
    return texts.map((t) => t.text);
  }

  // each level is a dashed price line on the panel's first line; the library gives back what it drew
  function levelLines(series, levels) {
    levels.forEach((level) => {
      series.createPriceLine({
        price: level.value,
        title: level.name,
        color: "darkgray",
        lineWidth: 1,
        lineStyle: LightweightCharts.LineStyle.Dashed,
      });
    });
    if (!levels.length) return [];
    return series.priceLines().map((line) => ({
      title: line.options().title,
      price: line.options().price,
    }));
  }

  function addLine(chart, line, pane) {
    const series = chart.addSeries(
      LightweightCharts.LineSeries,
      {
        title: line.name,
        color: line.color,
        priceFormat: {
          type: "price",
          precision: line.precision,
          minMove: 10 ** -line.precision,
        },
      },
      pane,
    );
    series.setData(line.points);
    return series;
  }

  function described(series) {
    const values = series
      .data()
      .filter((p) => "value" in p)
      .map((p) => p.value);
    return {
      name: series.options().title,
      color: series.options().color,
      values: values.length,
      first: values.length ? values[0] : null,
      last: values.length ? values[values.length - 1] : null,
    };
  }
})();
