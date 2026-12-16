"use strict";

const main = document.querySelector("main");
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
const price = product => product.prices.at(-1);
const allocated = product => entries.reduce((sum, item) =>
  item.product === product ? sum + item.amount : sum, 0);
const available = () => demoBudget - entries.reduce((sum, item) => sum + item.amount, 0);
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
  return `<div class="art ${product.id}"><img alt="" src="${product.id}.svg"></div>`;
}

function bookmark(product) {
  return `<button class="bookmark" aria-label="Watch ${product.name}" data-watch="${product.id}"
    aria-pressed="${watched.has(product.id)}">${icon("bookmark")}</button>`;
}

function cards(list) {
  return `<div class="cards">${list.map(product => `
    <article class="card">
      <a href="#product/${product.id}">${artwork(product)}
        <h3>${product.name}</h3>
        <span class="muted">${product.seller} · ${product.category}</span>
        <strong>${money(price(product))}</strong>
      </a>
      ${bookmark(product)}
    </article>`).join("")}</div>`;
}

function results() {
  const needle = query.trim().toLowerCase();
  const matches = products.filter(product =>
    (category === "All" || category === product.category) &&
    [product.name, product.seller, product.category, product.variant]
      .some(value => value.toLowerCase().includes(needle)));
  return matches.length ? cards(matches) :
    `<div class="empty"><h3>No matching products</h3><p>Try a different name or category.</p>
      <button class="secondary" data-action="clear">Clear filters</button></div>`;
}

function explore() {
  const categories = ["All", ...new Set(products.map(product => product.category))];
  return `
    <section class="hero">
      <div class="wrap hero-inner">
        <div class="intro">
          <h1>Good things are<br><em>worth the wait.</em></h1>
          <p>Track prices and plan your savings before you buy.</p>
          <form role="search" id="search">
            ${icon("search")}
            <input aria-label="Search products" type="search" placeholder="Search products" maxlength="100">
            <button class="primary">Search</button>
          </form>
        </div>
        <div class="scene" aria-hidden="true">
          <svg viewBox="0 0 520 368" fill="none">
            <ellipse cx="275" cy="193" rx="190" ry="156" fill="#d3dfb6" transform="rotate(-18 275 193)"/>
            <path d="M30 253C-23 191 393 3 480 87c65 63-349 267-435 207" stroke="#708968" stroke-width="1.5" stroke-dasharray="5 6"/>
            <g stroke="#28483e" stroke-linecap="round" stroke-width="2.5" stroke-linejoin="round">
              <path d="M93 93q25-1 28-35 3 34 27 35-25 2-27 31-2-29-28-31Z" fill="#ffc765"/>
              <path d="M63 122q13-1 15-19 2 18 15 19-13 1-15 19-2-18-15-19Z" fill="#fff9dc"/>
              <path d="M403 310q20-1 22-28 2 27 22 28-20 2-22 27-2-25-22-27Z" fill="#ffc765"/>
              <path d="m416 56 8-21m5 33 24-14m-18 27 23-1"/>
            </g>
          </svg>
          <img alt="" src="camera.svg">
        </div>
      </div>
    </section>
    <section class="wrap collection" aria-labelledby="catalogue">
      <div class="toolbar">
        <h2 id="catalogue" tabindex="-1">${query.trim() ? "Search results" : "Explore products"}</h2>
        <div class="filters" role="group" aria-label="Category">${categories.map(value =>
          `<button data-filter="${value}" aria-pressed="${value === category}">${value}</button>`).join("")}</div>
      </div>
      <div id="results" aria-live="polite">${results()}</div>
    </section>`;
}

function chart(product) {
  const values = product.prices;
  const low = Math.min(...values);
  const high = Math.max(...values);
  const points = values.map((value, index) => [
    14 + 352 * index / (values.length - 1), 88 - 70 * (value - low) / (high - low || 1),
  ]);
  return `<section class="chart">
    <h2>Price history</h2>
    <p class="muted">${values.length} weekly samples · ${product.seller} · 2026</p>
    <svg viewBox="0 0 380 110" aria-hidden="true" fill="none" stroke="#28483e">
      <path d="M14 18h352M14 53h352M14 88h352" stroke="#cccfc6" stroke-dasharray="5 4"/>
      <polyline points="${points.join(" ")}" stroke-width="2.6"/>
      ${points.map(([x,y]) => `<circle cx="${x}" cy="${y}" r="4" fill="#c6d6a4" stroke-width="2"/>`).join("")}
    </svg>
    <div class="between muted"><span>${dates[0]}</span><span>${dates[values.length - 1]}</span></div>
    <dl class="stats"><div><dt>Low</dt><dd>${money(low)}</dd></div>
      <div><dt>Average</dt><dd>${money(Math.round(values.reduce((a,b) => a+b) / values.length))}</dd></div>
      <div><dt>High</dt><dd>${money(high)}</dd></div></dl>
    <details><summary>View dated prices</summary>
      <table><thead><tr><th>Date</th><th>Recorded price</th></tr></thead>
      <tbody>${values.map((value,i) => `<tr><td>${dates[i]} 2026</td><td>${money(value)}</td></tr>`).join("")}</tbody></table>
    </details></section>`;
}

function detail(product) {
  return `<div class="wrap page"><a class="back" href="#explore">${icon("back")} Explore</a>
    <div class="split">
      <div class="image-panel">${artwork(product)}${bookmark(product)}</div>
      <div>
        <span class="eyebrow">${product.category}</span>
        <h1>${product.name}</h1>
        <p>${product.variant} · ${product.seller}</p>
        <strong class="price">${money(price(product))}</strong>
        <p class="muted">Sample from ${dates[product.prices.length - 1]} 2026 · Excludes shipping</p>
        ${limit(product) > 0 ? `<a class="primary" href="#save/${product.id}">Plan in SaveCart ${icon("arrow")}</a>` :
          `<a class="primary" href="#savecart">See your goal</a>`}
        <p class="muted">Set a virtual goal. No purchase or money transfer.</p>
        ${chart(product)}
      </div>
    </div></div>`;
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
    ${productLine(product, `${product.variant} · ${money(price(product))}`)}
    <form id="amount-form">
      <label for="amount">Amount to set aside (₹)</label>
      <input id="amount" inputmode="decimal" autocomplete="off" maxlength="10"
        value="${amount / 100}" aria-describedby="hint error">
      <p class="muted" id="hint">Up to ${money(max)} for this goal · ${money(available())} available in your demo budget</p>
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
    ${productLine(product, product.variant)}
    <dl class="summary">
      <div><dt>Amount to set aside</dt><dd>${money(amount)}</dd></div>
      <div><dt>Goal after confirmation</dt><dd>${money(allocated(product) + amount)} of ${money(price(product))}</dd></div>
      <div><dt>Demo budget left</dt><dd>${money(available() - amount)}</dd></div>
    </dl>${disclosure}
    <button class="primary" data-action="confirm">Confirm virtual savings</button>
    <a class="secondary" href="#save/${product.id}">Edit</a>
    <a class="secondary" href="#product/${product.id}">Cancel</a>
  </div>`;
}

function dropExample(product) {
  if (product.id !== "mug") return "";
  if (price(product) === 30000) {
    return `<button class="secondary" data-action="drop">Preview price drop to ₹199</button>`;
  }
  const {shortfall, remainder} = position(allocated(product), price(product));
  return `<div class="notice drop" role="status"><strong>Demo price drop · ₹300 → ₹199</strong>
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
  const titles = {watchlist: "Watchlist", savecart: "SaveCart", history: "Savings history"};
  const goals = products.filter(product => allocated(product) > 0);
  let body;
  if (view === "watchlist") {
    body = watched.size ? cards(products.filter(product => watched.has(product.id))) :
      `<p>Use the bookmark on a product to watch it here.</p>`;
  } else if (!entries.length) {
    body = `<p>Choose a product and plan your first virtual goal.</p>`;
  } else if (view === "history") {
    body = entries.slice().reverse().map((entry,i) => productLine(entry.product,
      `Entry ${entries.length-i} · ${money(entry.amount)} added to virtual goal`)).join("");
  } else {
    body = `<p>${money(available())} of ${money(demoBudget)} available in your virtual budget</p>` +
      goals.map(product => `<section class="goal">
        ${productLine(product, `${money(allocated(product))} set aside · ${money(price(product))} latest sample`)}
        <progress aria-label="${product.name} goal" max="${price(product)}" value="${Math.min(allocated(product), price(product))}"></progress>
        ${limit(product) ? `<a href="#save/${product.id}" class="secondary">Add to goal</a>` : "<p>Goal covered</p>"}
        ${dropExample(product)}</section>`).join("");
  }
  return `<div class="wrap page ${view === "watchlist" ? "" : "narrow"}">
    <h1>${titles[view]}</h1>${body}
    ${view === "watchlist" ? "" : disclosure}
    <a class="back" href="#explore">${icon("back")} Explore products</a></div>`;
}

function admin() {
  return `<div class="wrap page">
    <span class="eyebrow">Read-only design preview</span><h1>Catalogue admin</h1>
    <p>4 synthetic products · 4 fictional sellers · ${products.reduce((n,p) => n+p.prices.length,0)} observations</p>
    <p class="notice">Admin sign-in and writes are disabled. This sample shows the layout after sign-in.</p>
    <div class="split">
      <section><h2>Latest samples</h2>${products.map(p => productLine(p, `${p.seller} · ${money(price(p))}`)).join("")}</section>
      <section><h2>Record a price</h2>
        <fieldset disabled><label>Product<select><option>Speckled mug</option></select></label>
        <label>Seller<select><option>Clay House</option></select></label>
        <label>Observed price (₹)<input value="300"></label>
        <button class="primary">Add price</button><button class="secondary">Import CSV</button>
        <button class="secondary">Add product</button><button class="secondary">Add seller</button></fieldset>
      </section>
    </div></div>`;
}

function render() {
  const [view, id] = location.hash.slice(1).split("/");
  const product = products.find(p => p.id === id);
  if (view !== "review" && view !== "save") draft = undefined;
  let current = view;
  if (view === "product" && product) main.innerHTML = detail(product);
  else if (view === "save" && product && limit(product)) main.innerHTML = save(product);
  else if (view === "review" && draft) main.innerHTML = review();
  else if (view === "confirmed" && receipt) main.innerHTML = confirmed();
  else if (["history", "watchlist", "savecart"].includes(view)) main.innerHTML = collection(view);
  else if (view === "admin") main.innerHTML = admin();
  else {
    main.innerHTML = explore();
    document.querySelector("#search input").value = query;
    current = "explore";
  }
  const tab = ["save","review","confirmed"].includes(current) ? "savecart" : current === "product" ? "explore" : current;
  for (const link of document.querySelectorAll("nav a")) {
    if (link.hash === "#" + tab) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  document.title = main.querySelector("h1").innerText.replace(/\n/g, " ") + " · WorthWait demo";
  main.focus({preventScroll: true});
  window.scrollTo(0, 0);
}

function updateResults() {
  const heading = document.querySelector("#catalogue");
  heading.textContent = query.trim() ? "Search results" : "Explore products";
  document.querySelector("#results").innerHTML = results();
  for (const filter of document.querySelectorAll("[data-filter]")) {
    filter.setAttribute("aria-pressed", filter.dataset.filter === category);
  }
}

main.addEventListener("submit", event => {
  event.preventDefault();
  if (event.target.id === "search") {
    query = event.target.querySelector("input").value;
    category = "All";
    updateResults();
    document.querySelector("#catalogue").focus();
    return;
  }
  const product = products.find(p => p.id === location.hash.split("/")[1]);
  const input = document.querySelector("#amount");
  const amount = parsePaise(input.value);
  if (!amount || amount > limit(product)) {
    document.querySelector("#error").textContent = `Enter ₹0.01 to ${money(limit(product))} with up to two decimal places.`;
    input.setAttribute("aria-invalid", "true");
    input.focus();
    return;
  }
  draft = {product, amount};
  location.hash = "review";
});

main.addEventListener("click", event => {
  const button = event.target.closest("button");
  if (!button) return;
  const {action, watch, filter} = button.dataset;
  if (watch) {
    if (watched.has(watch)) watched.delete(watch);
    else watched.add(watch);
    if (location.hash === "#watchlist") render();
    else button.setAttribute("aria-pressed", watched.has(watch));
  } else if (filter || action === "clear") {
    category = filter || "All";
    if (!filter) {
      query = "";
      document.querySelector("#search input").value = "";
      document.querySelector("#catalogue").focus();
    }
    updateResults();
  } else if (action === "confirm" && draft) {
    receipt = draft;
    entries.push(receipt);
    draft = undefined;
    location.replace("#confirmed");
  } else if (action === "drop") {
    const mug = products.find(product => product.id === "mug");
    if (price(mug) === 30000) mug.prices.push(19900);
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
