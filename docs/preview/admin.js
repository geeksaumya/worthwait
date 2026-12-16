"use strict";

function admin() {
  const rows = listings.flatMap(item => item.points.map(p => ({item, ...p}))).sort((a,b) => b.time - a.time);
  return `<div class="wrap page admin">
    <span class="eyebrow">Admin dashboard · Local simulation</span><h1>Catalogue admin</h1>
    <p>${products.length} synthetic products · ${new Set(listings.map(p => p.seller)).size} fictional sellers · ${rows.length} observations</p>
    <p class="notice">Use fictional data only. Changes affect this tab and disappear on reload. No sign-in, upload or server writes.</p>
    <div class="split">
      <section><h2>Record a price</h2>
        <form id="manual">
          <label>Product and seller<select name="listing">${listings.map(item =>
            `<option value="${item.id}">${item.name} · ${item.seller}</option>`).join("")}</select></label>
          <div class="pair"><label>Price (₹)<input name="price" inputmode="decimal" required></label>
          <label>MRP (₹, optional)<input name="mrp" inputmode="decimal"></label></div>
          <label>Observed at (UTC)<input type="datetime-local" name="time" required></label>
          <label>Availability<select name="stock">${Object.entries(stockLabels).map(([value, label]) =>
            `<option value="${value}">${label}</option>`).join("")}</select></label>
          <button class="primary">Add price</button>
        </form>
      </section>
      <section><h2>Import CSV</h2>
        <p class="muted">Up to 100 observations, 64 KiB. Use the sample headings, existing listings, INR and ISO times with an offset. Plain fields only, without quotes.</p>
        <form id="import">
          <label>Local CSV file<input type="file" accept=".csv,text/csv" id="file"></label>
          <label>CSV preview<textarea id="csv" spellcheck="false" rows="7" maxlength="65536" required></textarea></label>
          <button class="primary">Review CSV</button>
          <button type="button" class="secondary" data-action="sample">Use sample</button>
        </form>
      </section>
    </div>
    <div id="report" role="status" tabindex="-1"></div>
    <section class="activity"><h2>Recent observations</h2>
      ${rows.slice(0, 4).map(row => productLine(row.item, `${row.item.seller} · ${money(row.price)} · ${timestamp(row)} · ${row.source}`)).join("")}
    </section>
    <details class="management">
      <summary>Product and seller management</summary>
      <p class="muted">Form preview only. Catalogue changes will require an authenticated administrator.</p>
      <div class="split">
        <fieldset disabled><legend>New product</legend>
          <label>Product name<input></label><label>Category<input></label>
          <label>Brand (optional)<input></label>
          <button class="primary">Add product</button></fieldset>
        <fieldset disabled><legend>New seller</legend>
          <label>Seller name<input></label><label>Website (optional)<input type="url"></label>
          <button class="primary">Add seller</button></fieldset>
      </div>
    </details>
  </div>`;
}

function report(message, confirm = false) {
  const output = document.querySelector("#report");
  output.className = "notice";
  output.textContent = message;
  if (confirm) {
    const button = document.createElement("button");
    button.className = "primary";
    button.dataset.action = "apply";
    button.textContent = "Import CSV";
    output.append(button);
  }
  output.focus();
}

function finishIntake(batch, preview) {
  const {errors, ready, duplicates} = batch;
  const extra = duplicates.length ? ` (rows ${duplicates.join(", ")})` : "";
  const totals = `${errors.length} rejected · ${duplicates.length} duplicates${extra}`;
  if (errors.length || !ready.length) {
    report([`0 added · ${totals}`, ...errors].join("\n"));
  } else if (preview) {
    report(`${ready.length} ready · ${totals}`, true);
  } else {
    const count = applyBatch(batch);
    render();
    report(`${count} added · ${totals}`);
  }
}

function recordPrice(form) {
  const data = new FormData(form);
  const item = listings.find(p => p.id === data.get("listing"));
  const row = [item.name, item.seller, data.get("price"), data.get("mrp"), "INR", data.get("stock"), `${data.get("time")}Z`];
  finishIntake(checkRows([row], listings, parsePaise, "Manual"), false);
}

async function loadCsv(input) {
  const field = main.querySelector("#csv");
  const file = input.files[0];
  field.value = "";
  document.querySelector("#report").replaceChildren();
  if (!file) return;
  if (file.size > maxBytes) return report("File exceeds 64 KiB.");
  try {
    const text = await file.text();
    if (field.isConnected && file === input.files[0]) {
      field.value = text;
      document.querySelector("#report").replaceChildren();
    }
  } catch {
    if (field.isConnected) report("Could not read the local file.");
  }
}
