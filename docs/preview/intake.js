"use strict";

const csvHeader = "product_name,seller_name,price,mrp,currency,availability,observed_at";
const sampleCsv = `${csvHeader}
Speckled mug,Clay House,295,450,INR,in_stock,2026-12-10T10:00:00Z
Speckled mug,North Lane,310,450,INR,in_stock,2026-12-10T08:00:00Z`;
const maxBytes = 65536;
const stockLabels = {in_stock: "In stock", out_of_stock: "Out of stock", unknown: "Unknown"};

function instant(value) {
  const match = /^(\d{4}-\d{2}-\d{2})T(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d(?:\.\d{1,3})?)?(Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)$/.exec(value);
  if (!match) return NaN;
  const day = new Date(match[1]);
  if (!Number.isFinite(day.getTime()) || !day.toISOString().startsWith(match[1])) return NaN;
  return Date.parse(value);
}

function validatePoint(fields, parseMoney, now) {
  const [amount, reference, currency, stock, observed] = fields;
  const time = instant(observed);
  const price = parseMoney(amount);
  const mrp = reference ? parseMoney(reference) : null;
  if (!price) return {error: "Use a positive price with at most two decimals."};
  if (reference && mrp === null) return {error: "Invalid MRP."};
  if (currency !== "INR") return {error: "Currency must be INR."};
  if (!Object.hasOwn(stockLabels, stock)) return {error: "Unknown availability."};
  if (!Number.isFinite(time) || time > now) return {error: "Use a valid past ISO date and time with a UTC offset."};
  return {point: {price, mrp, time, stock}};
}

function checkRows(rows, listings, parseMoney, source, now = Date.now()) {
  const ready = [];
  const errors = [];
  const duplicates = [];
  rows.forEach((fields, index) => {
    const line = index + (source === "CSV" ? 2 : 1);
    const [name, seller, ...data] = fields;
    const matches = listings.filter(p => p.name === name && p.seller === seller);
    const reject = reason => errors.push(`Row ${line} · ${reason}`);
    if (fields.length !== 7) return reject("Expected seven fields.");
    if (matches.length !== 1) return reject("Unknown or ambiguous product and seller.");
    const {point, error} = validatePoint(data, parseMoney, now);
    if (error) return reject(error);
    const listing = matches[0];
    const prior = listing.points.find(p => p.time === point.time) ||
      ready.find(row => row.listing === listing && row.point.time === point.time)?.point;
    if (prior) {
      if (["price", "mrp", "stock"].every(key => prior[key] === point[key])) duplicates.push(line);
      else reject("Conflicting observation at this time.");
      return;
    }
    ready.push({listing, point: {...point, source}});
  });
  return {ready, errors, duplicates};
}

function reviewCsv(text, listings, parseMoney) {
  const invalid = message => ({ready: [], duplicates: [], errors: [message]});
  if (new TextEncoder().encode(text).length > maxBytes) return invalid("File exceeds 64 KiB.");
  const [header, ...lines] = text.replace(/^\uFEFF/, "").replace(/\r?\n$/, "").split(/\r?\n/);
  if (header !== csvHeader) return invalid("Use the exact seven headings in the sample.");
  if (!lines.length || lines.length > 100) return invalid("Provide 1 to 100 rows.");
  // Intentionally narrow practice format. Reject quoting instead of misreading escaped commas.
  if (text.includes('"')) return invalid("Use plain, unquoted fields in this preview.");
  return checkRows(lines.map(line => line.split(",").map(value => value.trim())), listings, parseMoney, "CSV");
}

function applyBatch(batch) {
  if (batch.errors.length) return 0;
  for (const {listing, point} of batch.ready) {
    listing.points.push(point);
    listing.points.sort((a, b) => a.time - b.time);
  }
  return batch.ready.length;
}

if (typeof module !== "undefined") {
  module.exports = {reviewCsv, sampleCsv, csvHeader, applyBatch, instant};
}
