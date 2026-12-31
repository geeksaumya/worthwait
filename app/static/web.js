"use strict";

const statusLine = document.querySelector("#status");
let timeout;
function announce(message) {
  clearTimeout(timeout);
  statusLine.textContent = message;
  timeout = setTimeout(() => { statusLine.textContent = ""; }, 4000);
}

const example = document.querySelector("[data-example]");
if (example) {
  example.hidden = document.querySelector("[data-or]").hidden = false;
  example.onclick = () => {
    const input = document.querySelector("#search input");
    input.value = example.dataset.example;
    input.focus();
  };
}
const seller = document.querySelector("#seller");
if (seller) {
  seller.form.querySelector("button").hidden = true;
  seller.onchange = () => seller.form.requestSubmit();
}
document.addEventListener("submit", event => {
  if (!event.defaultPrevented) announce("Loading prices…");
});

// Only a listing key and a target in integer paise are kept in this tab.
const storageKey = "worthwait.tracking.v1";
function preferences() {
  try {
    const rows = JSON.parse(sessionStorage.getItem(storageKey) || "[]");
    return new Map(rows.filter(([key, target]) =>
      /^\d{1,10}\/\d{1,10}\/(including|excluding)_shipping$/.test(key)
      && (target === null || (Number.isSafeInteger(target) && target > 0))));
  } catch {
    return new Map();
  }
}
const saved = preferences();
function save(key, value, message) {
  const next = new Map(saved);
  if (value === undefined) next.delete(key);
  else next.set(key, value);
  try {
    sessionStorage.setItem(storageKey, JSON.stringify([...next]));
  } catch {
    announce("Tab storage unavailable. Your changes could not be saved.");
    return false;
  }
  if (value === undefined) saved.delete(key);
  else saved.set(key, value);
  announce(message);
  return true;
}

const alertButton = document.querySelector("#alert");
const targetForm = document.querySelector("#target-form");
function sync(button) {
  const key = button.dataset.watch;
  button.hidden = false;
  button.setAttribute("aria-pressed", saved.has(key));
  if (!alertButton) return;
  const target = saved.get(key);
  button.querySelector("span").textContent = saved.has(key) ? "Tracking" : "Track price";
  alertButton.hidden = false;
  alertButton.firstChild.textContent = target ? "Edit alert " : "Set price alert ";
  document.querySelector("#remove").hidden = !target;
  document.querySelector("#target").value = target ? target / 100 : "";
}

for (const button of document.querySelectorAll("[data-watch]")) {
  const key = button.dataset.watch;
  sync(button);
  button.onclick = () => {
    if (saved.get(key)) {
      announce("Remove the alert first to stop tracking this price.");
      return;
    }
    if (saved.has(key)) save(key, undefined, "Removed from this tab’s watchlist.");
    else save(key, null, "Tracking in this tab only. No notifications sent.");
    sync(button);
  };
}
if (alertButton) {
  const watch = document.querySelector("[data-watch]");
  const key = watch.dataset.watch;
  const input = document.querySelector("#target");
  const toggle = () => {
    targetForm.hidden = !targetForm.hidden;
    alertButton.setAttribute("aria-expanded", !targetForm.hidden);
    (targetForm.hidden ? alertButton : input).focus();
  };
  alertButton.onclick = toggle;
  input.oninput = () => input.setCustomValidity("");
  targetForm.onsubmit = event => {
    event.preventDefault();
    const match = /^(\d{1,7})(?:\.(\d{1,2}))?$/.exec(input.value.trim());
    const paise = match && Number(match[1] + (match[2] || "").padEnd(2, "0"));
    if (!paise) {
      input.setCustomValidity("Enter a positive amount with up to seven digits and two decimal places.");
      input.reportValidity();
    } else if (save(key, paise, "Alert saved for this tab. Check Alerts for the latest reading.")) {
      sync(watch);
      toggle();
    }
  };
  document.querySelector("#remove").onclick = () => {
    if (save(key, null, "Alert removed. This tab still tracks the price.")) {
      sync(watch);
      toggle();
    }
  };
}

async function read(path) {
  const response = await fetch(path, {signal: AbortSignal.timeout(8000)});
  if (!response.ok) throw new Error("Listing unavailable");
  return response.json();
}
function amount(paise) {
  return "₹" + (paise / 100).toLocaleString("en-IN", {maximumFractionDigits: 2});
}
async function loadItem(key, target, alerts) {
  const [id, listing, basis] = key.split("/");
  const query = "?listing_id=" + listing + "&basis=" + basis;
  const row = document.createElement("article");
  const title = document.createElement("h2");
  const note = document.createElement("p");
  const remove = document.createElement("button");
  remove.className = "secondary";
  remove.textContent = alerts ? "Remove alert" : target ? "Remove tracking and alert" : "Stop tracking";
  remove.onclick = () => {
    if (save(key, alerts ? null : undefined, "Removed from this tab.")) {
      row.remove();
      if (!following.children.length) following.textContent = "No saved prices here yet.";
    }
  };
  row.append(title, note, remove);
  try {
    const api = "/api/v1/products/" + id;
    const [product, stats] = await Promise.all([read(api), read(api + "/analytics" + query)]);
    const variant = product.variants.find(item => item.id === stats.variant_id);
    const offer = variant.listings.find(item => item.id === stats.listing_id);
    const link = document.createElement("a");
    link.href = "/products/" + id + query;
    link.textContent = product.name + " · " + offer.seller.name;
    title.append(link);
    const point = stats.latest;
    const parts = [variant.variant_key, basis.replace("_", " ")];
    if (point) {
      parts.push(Number.isSafeInteger(point.price_paise) ? amount(point.price_paise) : "See exact price",
        point.observed_at.slice(0, 10), point.availability.replaceAll("_", " "), stats.freshness);
    } else parts.push("No price yet");
    if (target) {
      parts.push("Target " + amount(target));
      if (point?.availability === "in_stock" && point.price_paise <= target) {
        parts.push(stats.freshness === "recent" ? "Target reached in sample" : "Past sample met target");
      }
    }
    note.textContent = parts.join(" · ");
  } catch {
    title.textContent = "Listing unavailable";
    note.textContent = "Refresh to try again or remove this entry.";
  }
  return row;
}
const following = document.querySelector("#following");
async function refresh() {
  const alerts = following.dataset.kind === "alerts";
  const entries = [...saved].filter(([, target]) => !alerts || target);
  following.textContent = entries.length ? "Loading prices…" : "No saved prices here yet.";
  // Bound simultaneous API calls even for a long watchlist.
  for (let index = 0; index < entries.length; index += 4) {
    const rows = await Promise.all(entries.slice(index, index + 4).map(([key, target]) =>
      loadItem(key, target, alerts)));
    if (!index) following.replaceChildren();
    following.append(...rows);
  }
}
if (following) refresh();
window.addEventListener("pageshow", event => {
  if (event.persisted) location.reload();
});
