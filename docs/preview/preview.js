"use strict";

const main = document.querySelector("main");
const listings = makeListings();
const targets = new Map();
const watched = new Set();
const entries = [];
let draft;
let receipt;
let query = "";
let category = "All";

const money = paise => "₹" + (paise / 100).toLocaleString("en-IN", {
  minimumFractionDigits: paise % 100 ? 2 : 0,
  maximumFractionDigits: 2,
});
const price = product => product.points.at(-1)?.price;
const allocated = product => entries.reduce((sum, item) =>
  item.product === product ? sum + item.amount : sum, 0);
const available = () => virtualBudget - entries.reduce((sum, item) => sum + item.amount, 0);
const limit = product => Math.min(available(), position(allocated(product), price(product)).shortfall);
const disclosure = `<p class="notice"><strong>Virtual savings only.</strong> No money moves.
  No bank balance is checked. Nothing is bought, ordered or delivered.</p>`;

const symbols = {
  search: '<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/>',
  bookmark: '<path d="M6 3h12a1 1 0 0 1 1 1v17l-7-5-7 5V4a1 1 0 0 1 1-1Z"/>',
  arrow: '<path d="M3 12h17m-7-7 7 7-7 7"/>',
  back: '<path d="M21 12H4m7-7-7 7 7 7"/>',
  check: '<path d="m4 12 5 5L20 6"/>',
};

function icon(name) {
  return `<svg class="icon" aria-hidden="true" width="20" height="20" viewBox="0 0 24 24"
    stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round"
    stroke-linejoin="round">${symbols[name]}</svg>`;
}

function artwork(product) {
  return `<div class="art ${product.productId}"><img alt="" src="images/${product.productId}.webp"></div>`;
}

function bookmark(item, expanded = false) {
  const tracked = watched.has(item.id);
  const label = expanded ? (tracked ? "Tracking" : "Track price") : "";
  return `<button class="${expanded ? "track" : "bookmark"}" data-watch="${item.id}"
    aria-label="${label || `Watch ${item.name}`}" aria-pressed="${tracked}">${icon("bookmark")}${label}</button>`;
}

function cards(list) {
  return `<div class="cards">${list.map(item => {
    const stats = analyse(item.points);
    const last = item.points.at(-1);
    const target = targets.get(item.id);
    return `<article class="card">
      <a href="#product/${item.id}">${artwork(item)}
        <div><h3>${item.name}</h3><span class="muted">${item.seller} · ${item.category}</span>
          ${target ? `<div class="target">Target ${money(target)}${last && last.price <= target && last.stock === "in_stock" ? " · Reached" : ""}</div>` : ""}</div>
        ${last ? `<div class="observed">${dayLabel.format(last.time)}<span class="muted">${item.points.length} readings</span></div>
          <div class="spark">${sparkline(item.points, stats)}</div>
          <div class="price-cell"><strong>${money(last.price)}</strong>
          <span class="muted">${stats.percent === null ? "First price" : `${sign(stats.percent)}${percent(stats.percent)}`}</span></div>` :
          '<span class="price-cell muted">No prices yet</span>'}
      </a>${bookmark(item)}
    </article>`;
  }).join("")}</div>`;
}

function results() {
  const needle = query.trim().toLowerCase();
  const isUrl = /^(?:[a-z]+:|www\.|\/\/)/.test(needle);
  // Keep each product once, using its most recently observed matching listing.
  const recent = [...listings].sort((a,b) => (b.points.at(-1)?.time ?? 0) - (a.points.at(-1)?.time ?? 0));
  const matches = [];
  for (const item of recent) {
    if (category !== "All" && category !== item.category) continue;
    if (matches.some(other => other.productId === item.productId)) continue;
    const fields = [item.name, item.brand, item.seller, item.category, item.variant];
    if (fields.some(value => value.toLowerCase().includes(needle))) matches.push(item);
  }
  return !isUrl && matches.length ? cards(matches) :
    `<div class="empty"><h3>${isUrl ? "Link not in this catalogue" : "No matching products"}</h3>
      <p>${isUrl ? "Only known sample links work here. No retailer was contacted." : "Try a different name or category."}</p>
      <button class="secondary" data-action="clear">Clear filters</button></div>`;
}

function explore() {
  const categories = ["All", ...new Set(products.map(product => product.category))];
  return `
    <section class="hero">
      <div class="hero-inner">
        <div class="intro">
          <h1>Check a product’s<br><em>price history.</em></h1>
          <p>Compare sellers and see how the latest price measures up.</p>
          <form role="search" id="search">
            ${icon("search")}
            <input aria-label="Product name or retailer URL" type="search" placeholder="Product name or retailer URL" maxlength="500">
            <button class="primary">Search ${icon("arrow")}</button>
          </form>
          <div class="try">Try <button data-action="example">a sample retailer link</button> or search “mug”.</div>
        </div>
        <div class="scene" aria-hidden="true">
          <img src="images/hero.webp" alt="" fetchpriority="high" width="1536" height="1024">
        </div>
      </div>
    </section>
    <section class="wrap collection" aria-labelledby="catalogue">
      <div class="toolbar">
        <h2 id="catalogue" tabindex="-1">${query.trim() ? "Search results" : "Recent prices"}</h2>
        <div class="filters" role="group" aria-label="Category">${categories.map(value =>
          `<button data-filter="${value}" aria-pressed="${value === category}">${value}</button>`).join("")}</div>
      </div>
      <p class="muted">Sample prices · Change since the previous reading</p>
      <div id="results" aria-live="polite">${results()}</div>
    </section>`;
}

function alertForm(item) {
  const target = targets.get(item.id);
  return `<div class="wrap narrow page">
    <a class="back" href="#product/${item.id}">${icon("back")} Price history</a>
    <span class="eyebrow">Price tracking</span><h1>${target ? "Edit alert" : "Set price alert"}</h1>
    ${productLine(item, `${item.seller} · ${price(item) ? money(price(item)) : "No price yet"}`)}
    <form id="target-form">
      <label for="target">Target price (₹)</label>
      <input id="target" inputmode="decimal" maxlength="10" aria-describedby="hint error" value="${target ? target / 100 : ""}">
      <p class="muted" id="hint">Track this seller and flag an in-stock sample at or below your target in Alerts. No notifications are sent. Reloading clears the alert.</p>
      <p id="error" role="alert"></p>
      <button class="primary">Save alert</button>
      ${target ? `<button type="button" class="secondary" data-action="remove-alert">Remove alert</button>` : ""}
      <a class="secondary" href="#product/${item.id}">Cancel</a>
    </form></div>`;
}

function productLine(product, label) {
  return `<a class="item" href="#product/${product.id}">${artwork(product)}
    <div><h3>${product.name}</h3><span class="muted">${label}</span></div></a>`;
}

function save(product) {
  const max = limit(product);
  const amount = draft?.product === product ? draft.amount : max;
  return `<div class="wrap narrow page">
    <a class="back" href="#product/${product.id}">${icon("back")} Product details</a>
    <span class="eyebrow">SaveCart · Virtual goal</span><h1>Plan your savings</h1>
    ${productLine(product, `${product.variant} · ${product.seller} · ${money(price(product))}`)}
    <form id="amount-form">
      <label for="amount">Amount to set aside (₹)</label>
      <input id="amount" inputmode="decimal" autocomplete="off" maxlength="10"
        value="${amount / 100}" aria-describedby="hint error">
      <p class="muted" id="hint">Up to ${money(max)} for this goal · ${money(available())} available in your virtual budget</p>
      <p id="error" role="alert"></p>
      ${disclosure}
      <button class="primary">Review savings ${icon("arrow")}</button>
      <a class="secondary" href="#product/${product.id}">Cancel</a>
    </form></div>`;
}

function review() {
  const {product, amount} = draft;
  return `<div class="wrap narrow page">
    <span class="eyebrow">SaveCart · Virtual goal</span><h1>Review savings</h1>
    ${productLine(product, `${product.variant} · ${product.seller}`)}
    <dl class="summary">
      <div><dt>Amount to set aside</dt><dd>${money(amount)}</dd></div>
      <div><dt>Goal after confirmation</dt><dd>${money(allocated(product) + amount)} of ${money(price(product))}</dd></div>
      <div><dt>Virtual budget left</dt><dd>${money(available() - amount)}</dd></div>
    </dl>${disclosure}
    <button class="primary" data-action="confirm">Confirm virtual savings</button>
    <a class="secondary" href="#save/${product.id}">Edit</a>
    <a class="secondary" href="#product/${product.id}">Cancel</a>
  </div>`;
}

function canDrop(product) {
  return price(product) === 30000 && product.points.at(-1).time === startTime + week * 5;
}

function dropExample(product) {
  if (product.id !== "mug") return "";
  if (canDrop(product)) {
    return `<button class="secondary" data-action="drop">Preview price drop to ₹199</button>`;
  }
  if (product.points.at(-1).source !== "Scenario") return "";
  const {shortfall, remainder} = position(allocated(product), price(product));
  return `<div class="notice drop" role="status"><strong>Simulated price drop · ₹300 → ₹199</strong>
    <p>Clay House · 13 Dec 2026 · Excludes shipping</p>
    <p>${shortfall ? `${money(shortfall)} still needed` : `Potential remainder of ${money(remainder)}`}
    if you buy separately at ₹199. Your virtual allocation is unchanged.</p></div>`;
}

function confirmed() {
  const {product, amount} = receipt;
  return `<div class="wrap narrow page">
    <span class="seal">${icon("check")}</span>
    <span class="eyebrow">SaveCart · Savings confirmation</span>
    <h1>Virtual savings confirmed</h1>
    ${productLine(product, `${money(amount)} added · ${money(allocated(product))} set aside`)}
    ${disclosure}
    <a class="primary" href="#history">View savings history ${icon("arrow")}</a>
    ${dropExample(product)}
  </div>`;
}

function collection(view) {
  const titles = {watchlist: "Watchlist", alerts: "Price alerts", savecart: "SaveCart", history: "Savings history"};
  const goals = listings.filter(product => allocated(product) > 0);
  let body;
  if (view === "watchlist") {
    body = watched.size ? cards(listings.filter(product => watched.has(product.id))) :
      `<p>Use the bookmark on a product to watch it here.</p>`;
  } else if (view === "alerts") {
    body = targets.size ? "<p>In-stock target checks for this tab only. No notifications are sent.</p>" +
      cards(listings.filter(p => targets.has(p.id))) : "<p>Choose Set price alert on a product to add a target.</p>";
  } else if (!entries.length) {
    body = `<p>Choose a product and plan your first virtual goal.</p>`;
  } else if (view === "history") {
    body = entries.slice().reverse().map((entry,i) => productLine(entry.product,
      `Entry ${entries.length-i} · ${money(entry.amount)} added to virtual goal · ${entry.product.seller}`)).join("");
  } else {
    body = `<p>${money(available())} of ${money(virtualBudget)} available in your virtual budget</p>` +
      goals.map(product => `<section class="goal">
        ${productLine(product, `${money(allocated(product))} set aside · ${money(price(product))} latest sample · ${product.seller}`)}
        <progress aria-label="${product.name} goal" max="${price(product)}" value="${Math.min(allocated(product), price(product))}"></progress>
        ${limit(product) ? `<a href="#save/${product.id}" class="secondary">Add to goal</a>` : "<p>Goal covered</p>"}
        ${dropExample(product)}</section>`).join("");
  }
  const personal = view === "watchlist" || view === "alerts";
  return `<div class="wrap page ${personal ? "" : "narrow"}">
    <h1>${titles[view]}</h1>${body}
    ${view === "savecart" ? '<a class="secondary" href="#history">History</a>' : ""}
    ${personal ? "" : disclosure}
    <a class="back" href="#explore">${icon("back")} Explore products</a></div>`;
}

function currentItem() {
  return listings.find(p => p.id === location.hash.split("/")[1]);
}

function render() {
  const view = location.hash.slice(1).split("/")[0];
  const product = currentItem();
  if (view !== "review" && view !== "save") draft = undefined;
  let current = view;
  if (view === "product" && product) main.innerHTML = detail(product);
  else if (view === "alert" && product) main.innerHTML = alertForm(product);
  else if (view === "save" && product && limit(product)) main.innerHTML = save(product);
  else if (view === "review" && draft) main.innerHTML = review();
  else if (view === "confirmed" && receipt) main.innerHTML = confirmed();
  else if (["history", "watchlist", "alerts", "savecart"].includes(view)) main.innerHTML = collection(view);
  else if (view === "admin") main.innerHTML = admin();
  else {
    main.innerHTML = explore();
    document.querySelector("#search input").value = query;
    current = "explore";
  }
  const tabs = {save: "savecart", review: "savecart", confirmed: "savecart", history: "savecart",
    product: "explore", alert: "alerts"};
  for (const link of document.querySelectorAll("nav a")) {
    if (link.hash === "#" + (tabs[current] || current)) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  document.title = main.querySelector("h1").innerText.replace(/\n/g, " ") + " · WorthWait · Synthetic data";
  main.focus({preventScroll: true});
  window.scrollTo(0, 0);
}

function updateResults() {
  const heading = document.querySelector("#catalogue");
  heading.textContent = query.trim() ? "Search results" : "Recent prices";
  document.querySelector("#results").innerHTML = results();
  for (const filter of document.querySelectorAll("[data-filter]")) {
    filter.setAttribute("aria-pressed", filter.dataset.filter === category);
  }
}

function searchFor(value) {
  category = "All";
  const item = lookup(listings, value);
  if (item) {
    query = "";
    location.hash = `product/${item.id}`;
    return;
  }
  query = value.trim();
  document.querySelector("#search input").value = query;
  updateResults();
  document.querySelector("#catalogue").focus();
}

main.addEventListener("submit", event => {
  event.preventDefault();
  const form = event.target;
  if (form.id === "search") return searchFor(form.querySelector("input").value);
  if (form.id === "manual") return recordPrice(form);
  if (form.id === "import") return finishIntake(reviewCsv(form.querySelector("#csv").value, listings, parsePaise), true);
  const product = currentItem();
  const input = form.querySelector("input");
  const amount = parsePaise(input.value);
  const isTarget = form.id === "target-form";
  if (!amount || (!isTarget && amount > limit(product))) {
    document.querySelector("#error").textContent = isTarget ? "Enter a positive price with up to two decimal places." :
      `Enter ₹0.01 to ${money(limit(product))} with up to two decimal places.`;
    input.setAttribute("aria-invalid", "true");
    input.focus();
    return;
  }
  if (isTarget) {
    watched.add(product.id);
    targets.set(product.id, amount);
    location.hash = "alerts";
  } else {
    draft = {product, amount};
    location.hash = "review";
  }
});

main.addEventListener("change", event => {
  if (event.target.id === "seller") location.hash = `product/${event.target.value}`;
  if (event.target.id === "file") loadCsv(event.target);
});

main.addEventListener("input", event => {
  if (event.target.id === "csv") document.querySelector("#report").replaceChildren();
  if (event.target.matches("#target, #amount")) {
    event.target.removeAttribute("aria-invalid");
    document.querySelector("#error").textContent = "";
  }
});

main.addEventListener("click", event => {
  const button = event.target.closest("button");
  if (!button) return;
  const {action, watch, filter, days} = button.dataset;
  if (watch) {
    const tracked = watched.has(watch);
    if (tracked) watched.delete(watch);
    else watched.add(watch);
    if (location.hash === "#watchlist") return render();
    button.setAttribute("aria-pressed", !tracked);
    if (button.classList.contains("track")) {
      const label = tracked ? "Track price" : "Tracking";
      button.setAttribute("aria-label", label);
      button.innerHTML = icon("bookmark") + label;
    }
  } else if (days !== undefined) {
    main.innerHTML = detail(currentItem(), Number(days));
    main.querySelector(`[data-days="${days}"]`).focus({preventScroll: true});
  } else if (action === "example") {
    const field = main.querySelector("#search input");
    field.value = listings.find(p => p.id === "mug").url;
    field.focus();
  } else if (action === "remove-alert") {
    targets.delete(currentItem().id);
    location.hash = "alerts";
  } else if (action === "sample") {
    main.querySelector("#file").value = "";
    main.querySelector("#csv").value = sampleCsv;
    main.querySelector("#report").replaceChildren();
  } else if (action === "apply") {
    finishIntake(reviewCsv(main.querySelector("#csv").value, listings, parsePaise), false);
  } else if (action === "clear") {
    searchFor("");
  } else if (filter) {
    category = filter;
    updateResults();
  } else if (action === "confirm" && draft) {
    receipt = draft;
    entries.push(receipt);
    draft = undefined;
    location.replace("#confirmed");
  } else if (action === "drop") {
    const mug = listings.find(item => item.id === "mug");
    if (canDrop(mug)) {
      mug.points.push({...mug.points.at(-1), price: 19900, time: startTime + week * 6, source: "Scenario"});
    }
    render();
    document.querySelector(".drop").scrollIntoView({block:"nearest"});
  }
});

// Keep the current screen's URL when keyboard users skip navigation.
document.querySelector(".skip").addEventListener("click", event => {
  event.preventDefault();
  main.focus();
});
window.addEventListener("hashchange", render);
render();
