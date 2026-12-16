"use strict";

const dayLabel = new Intl.DateTimeFormat("en-GB", {day: "numeric", month: "short", timeZone: "UTC"});
const fullDate = new Intl.DateTimeFormat("en-GB", {
  day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit", timeZone: "UTC",
});
const timestamp = point => `${fullDate.format(point.time)} UTC`;
const percent = value => value === null ? "Unavailable" : `${Math.abs(value).toFixed(2)}%`;
const sign = value => value < 0 ? "−" : value > 0 ? "+" : "";
const metric = (label, value) => `<div><dt>${label}</dt><dd>${value}</dd></div>`;

function geometry(points, min, max) {
  const first = points[0].time;
  const span = points.at(-1).time - first;
  return points.map(({time, price}) => [
    span ? (time - first) / span * 100 : 50,
    max === min ? 50 : (max - price) / (max - min) * 100,
  ]);
}

function sparkline(points, stats) {
  if (points.length < 2) return "";
  return `<svg class="trend" aria-hidden="true" viewBox="-2 -6 104 112" preserveAspectRatio="none">
    <polyline points="${geometry(points, stats.min, stats.max).join(" ")}" stroke="currentColor"
      fill="none" stroke-width="1.6" vector-effect="non-scaling-stroke"/></svg>`;
}

function dateTicks(points, coords) {
  const last = points.length - 1;
  const sameDay = new Date(points[0].time).toISOString().slice(0,10) === new Date(points[last].time).toISOString().slice(0,10);
  let previous = -100;
  return points.map(({time}, index) => {
    const [x] = coords[index];
    const interior = index > 0 && index < last;
    // Only label real observations. Reserve room for the final date.
    if (interior && (sameDay || x - previous < 19 || x > 81)) return "";
    previous = x;
    const anchor = x === 0 ? "start" : x === 100 ? "end" : "middle";
    const label = sameDay && last ? new Date(time).toISOString().slice(11,19) : dayLabel.format(time);
    const compact = interior && (x < 34 || x >= 53);
    return `<text class="${compact ? "extra-date" : "date"}" x="${x}%" y="100%" dy="28"
      text-anchor="${anchor}">${label}</text>`;
  }).join("");
}

function plot(points, stats) {
  const {min, max, mean} = stats;
  const coords = geometry(points, min, max);
  const yMean = min === max ? 50 : (max - mean) / (max - min) * 100;
  const ticks = min === max ? [50] : max - min < 4 ? [0, 100] : [0, 25, 50, 75, 100];
  const spacing = `${money(max)}`.length > 8 ? " wide-axis" : "";
  return `<div class="plot${spacing}"><svg width="100%" height="100%" aria-hidden="true">
    <defs><linearGradient id="shade" x1="0" y1="0" x2="0" y2="1">
      <stop stop-color="var(--forest)" stop-opacity=".12"/>
      <stop offset="1" stop-color="var(--forest)" stop-opacity="0"/>
    </linearGradient></defs>
    ${ticks.map(y => `<line x2="100%" y1="${y}%" y2="${y}%" stroke="var(--line)"/>
      <text x="-10" text-anchor="end" y="${y}%" dy="4">${money(Math.round(max - (max - min) * y / 100))}</text>`).join("")}
    ${points.length < 2 ? "" : `<svg width="100%" height="100%" viewBox="0 0 100 100" preserveAspectRatio="none" overflow="visible">
      <polygon points="0,100 ${coords.join(" ")} 100,100" fill="url(#shade)"/>
      <polyline points="${coords.join(" ")}" stroke="var(--forest)" vector-effect="non-scaling-stroke"
        fill="none" stroke-linejoin="round" stroke-width="2.4"/></svg>
      <line y1="${yMean}%" x2="100%" y2="${yMean}%" stroke="var(--rose)" stroke-dasharray="5 5"/>`}
    ${coords.map(([x,y],i) => `<circle cx="${x}%" cy="${y}%" r="4.5" stroke-width="2"
      fill="${i === points.length-1 ? "var(--forest)" : "var(--paper)"}" stroke="var(--forest)">
      <title>${timestamp(points[i])} · ${money(points[i].price)}</title></circle>`).join("")}
    ${dateTicks(points, coords)}
  </svg></div>`;
}

function historyTable(points) {
  return `<details class="records"><summary>View dated prices (${points.length})</summary>
    <table><thead><tr><th>Observed · UTC</th><th>Price</th><th>MRP</th><th>Stock</th><th>Source</th></tr></thead>
    <tbody>${points.map(p => `<tr><td>${fullDate.format(p.time)}</td><td>${money(p.price)}</td>
      <td>${p.mrp === null ? "—" : money(p.mrp)}</td><td>${stockLabels[p.stock]}</td><td>${p.source}</td></tr>`).join("")}
    </tbody></table></details>`;
}

function historyChart(item, points, stats, days) {
  const options = [[7, "7 days"], [30, "30 days"], [0, "All time"]];
  return `<section class="chart" aria-label="Price history">
    <div class="toolbar"><h2>Price history</h2>
      <div class="filters" role="group" aria-label="History period">${options.map(([value, label]) =>
        `<button data-days="${value}" aria-pressed="${value === days}">${label}</button>`).join("")}</div>
    </div>
    ${stats ? `<div class="legend"><span>${item.seller}</span>${points.length > 1 ? "<span>Average</span>" : ""}</div>
      ${plot(points, stats)}
      <p class="muted">${coverage(points)} · Synthetic data</p>
      ${historyTable(points)}` :
      `<p class="empty">No recorded prices for this seller. Choose another seller to see its history.</p>`}
  </section>`;
}

function coverage(points) {
  const end = new Date(points.at(-1).time);
  const count = points.length;
  const start = new Date(points[0].time);
  const year = start.getUTCFullYear() !== end.getUTCFullYear() ? " " + start.getUTCFullYear() : "";
  return `${count} observation${count === 1 ? "" : "s"} · ${count > 1 ? dayLabel.format(start) + year + " – " : ""}${dayLabel.format(end)} ${end.getUTCFullYear()}`;
}

function summaryStats(stats) {
  if (!stats) return "";
  const {current, min, max, mean, change, percent: delta, volatility} = stats;
  return `<aside class="numbers"><div class="headline-price"><span class="eyebrow">Current price</span>
    <div class="latest">${money(current)}</div>
    <p class="delta">${delta === null ? "No previous price in this period" :
      `${sign(change)}${money(Math.abs(change))} (${sign(delta)}${percent(delta)}) since last reading`}</p></div>
    <div class="distribution"><dl>${metric("Minimum", money(min))}${metric("Maximum", money(max))}
      ${metric("Average", money(Math.round(mean)))}${metric("Volatility", percent(volatility))}</dl>
    <p class="muted">Volatility measures how far prices vary around their average.</p></div></aside>`;
}

function compareSellers(item, peers) {
  return `<section class="sellers"><h2>Compare sellers</h2>
    <p class="muted">Latest observations · Same variant · INR excluding shipping</p>
    ${peers.map(other => {
      const last = other.points.at(-1);
      return `<div class="seller-row"><div><h3>${other.seller}</h3>
        <div class="muted">${last ? `${last.source} · ${timestamp(last)}` : "No observations"}</div></div>
        <div>${last ? money(last.price) : "—"}<div class="muted">${last ? stockLabels[last.stock] : "Unknown"}</div></div>
        ${other === item ? '<span class="selected">Selected</span>' :
          `<a href="#product/${other.id}" aria-label="View ${other.seller} history">View history</a>`}</div>`;
    }).join("")}
  </section>`;
}

function discountPanel(points, stats) {
  if (!stats) return "";
  const {verdict, difference, discount} = stats;
  const mrp = points.at(-1).mrp;
  const comparison = difference === 0 ? "matches the average" :
    `is ${percent(difference)} ${difference > 0 ? "above" : "below"} the average`;
  return `<section class="discount"><h2>Discount analysis</h2>
    <p class="muted">${coverage(points)}</p>
    <h3>${verdict}</h3>
    <p>${discount === null ? "No usable MRP was recorded." :
      `The current price is ${percent(discount)} ${discount < 0 ? "above" : "off"} the listed MRP of ${money(mrp)}.`}
      ${points.length < 5 ? "At least five observations are needed for a historical comparison." :
        `The price ${comparison} for this seller over the selected period.`}</p>
    <details><summary>How we assess discounts</summary>
      <p>A price within 2% of the low is near the recorded low. Otherwise we compare it with the average, treating a gap within 5% as near average. These rules describe the sample. They cannot verify an MRP.</p>
      <p>Volatility is the population standard deviation divided by the mean, expressed as a percentage.</p></details>
  </section>`;
}

function detail(item, days = 0) {
  const peers = listings.filter(p => p.productId === item.productId);
  const points = windowPoints(item.points, days);
  const stats = analyse(points);
  const last = points.at(-1);
  return `<div class="wrap page analysis">
    <a class="back" href="#explore">${icon("back")} Back to search</a>
    <div class="identity">${artwork(item)}
      <div><span class="eyebrow">${item.brand} · ${item.category}</span>
        <h1>${item.name}</h1><p>${item.variant}</p></div>
      <label>Seller<select id="seller">${peers.map(p =>
        `<option value="${p.id}" ${p === item ? "selected" : ""}>${p.seller}</option>`).join("")}</select></label>
    </div>
    <p class="muted byline">${last ? `Last observed ${timestamp(last)} · ${last.source} · ${stockLabels[last.stock]}` :
      "No observations yet"} · Excludes shipping</p>
    <div class="columns">${historyChart(item, points, stats, days)}${summaryStats(stats)}</div>
    <div class="columns">${compareSellers(item, peers)}${discountPanel(points, stats)}</div>
    <div class="follow"><div><h2>Follow this price</h2>
      <p class="muted">${item.seller} · ${targets.has(item.id) ? `Alert at ${money(targets.get(item.id))} or less` : "This session only"}</p></div>
      ${bookmark(item, true)}
      <a class="primary" href="#alert/${item.id}">${targets.has(item.id) ? "Edit alert" : "Set price alert"} ${icon("arrow")}</a>
    </div>
    <p class="muted">Price prediction unavailable. Forecasts require a verified price history and a tested model.</p>
    ${last ? `<div class="optional"><span>Optional virtual savings · No purchase or money transfer</span>
      ${limit(item) > 0 ? `<a href="#save/${item.id}">Plan in SaveCart</a>` :
        `<a href="#savecart">See your goal</a>`}</div>` : ""}
  </div>`;
}
