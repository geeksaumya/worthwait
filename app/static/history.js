"use strict";

// The accessible rows are also the chart input. No parallel fetch or client-side statistics.
function drawHistory() {
  const canvas = document.querySelector(".chart canvas");
  const status = document.querySelector("#chart-status");
  const rows = [...document.querySelectorAll(".records tbody tr")];
  const points = rows.map(row => ({
    x: Date.parse(row.querySelector("time").dateTime),
    y: Number(row.dataset.paise) / 100,
    date: row.cells[0].textContent + " UTC",
    label: row.cells[1].textContent,
  }));
  // JS dates have millisecond resolution. Never collapse two distinct instants or paise.
  if (!window.Chart || rows.some((row, i) => !Number.isSafeInteger(Number(row.dataset.paise))
      || (i > 0 && points[i].x <= points[i - 1].x))) {
    status.textContent = "Chart unavailable. See the dated prices below.";
    document.querySelector(".records").open = true;
    return;
  }
  const first = points[0].x;
  const last = points.at(-1).x;
  const short = last - first < 86400000;
  const format = new Intl.DateTimeFormat("en-GB", {
    timeZone: "UTC",
    ...(short ? {hour: "2-digit", minute: "2-digit", second: "2-digit"} :
      {day: "numeric", month: "short", ...(last - first > 31536000000 ? {year: "2-digit"} : {})}),
  });
  const colors = getComputedStyle(document.documentElement);
  const color = token => colors.getPropertyValue("--" + token).trim();
  const mean = Number(canvas.dataset.mean);
  const datasets = [{
    data: points, clip: 8, borderWidth: 2.4, borderColor: color("forest"),
    backgroundColor: "rgba(24,62,52,.065)", fill: "start",
    pointRadius: points.length > 30 ? 2 : 4, pointHoverRadius: 6,
    pointBackgroundColor: points.map((_, i) => i === points.length - 1 ? color("forest") : color("paper")),
  }];
  if (Number(canvas.dataset.count) > 1) {
    datasets.push({
      data: [{x: first, y: mean}, {x: last, y: mean}],
      borderColor: color("rose"), borderDash: [5, 5], borderWidth: 1.5, pointRadius: 0,
    });
  }
  canvas.parentElement.hidden = false;
  new Chart(canvas, {
    type: "line",
    data: {datasets},
    options: {
      animation: false, maintainAspectRatio: false, parsing: false,
      interaction: {mode: "nearest", axis: "x", intersect: false},
      plugins: {
        legend: {display: false},
        tooltip: {
          filter: item => item.datasetIndex === 0,
          callbacks: {title: items => items[0]?.raw.date || "", label: item => item.raw.label},
        },
      },
      scales: {
        x: {
          type: "linear", min: first === last ? first - 1000 : first,
          max: first === last ? last + 1000 : last,
          grid: {display: false}, border: {display: false},
          // Restrict labels to actual measurements and preserve elapsed-time spacing.
          afterBuildTicks(axis) {
            const gap = (last - first) / Math.max(1, Math.min(6, Math.floor(axis.width / 90)));
            const ticks = [{value: first}];
            for (const {x} of points.slice(1, -1)) {
              if (x - ticks.at(-1).value >= gap && last - x >= gap) ticks.push({value: x});
            }
            if (first !== last) ticks.push({value: last});
            axis.ticks = ticks;
          },
          ticks: {autoSkip: false, maxRotation: 0, color: color("muted"), callback: x => format.format(x)},
        },
        y: {
          border: {display: false}, grid: {color: color("line")},
          ticks: {
            maxTicksLimit: 6, precision: 2, color: color("muted"), padding: 8,
            callback: y => "₹" + y.toLocaleString("en-IN", {maximumFractionDigits: 2}),
          },
        },
      },
    },
  });
  status.hidden = true;
}

try {
  drawHistory();
} catch {
  document.querySelector(".canvas").hidden = true;
  document.querySelector("#chart-status").textContent = "Chart unavailable. See the dated prices below.";
  document.querySelector(".records").open = true;
}
