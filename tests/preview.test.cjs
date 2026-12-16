const assert = require("node:assert/strict");
const test = require("node:test");
const { products, dates, parsePaise, position } = require("../docs/preview/sample.js");

test("parse INR without multiplying floating-point fractions", () => {
  for (const [value, expected] of [["0.01",1], [" 10.5 ",1050], ["300",30000], ["17.29",1729]]) {
    assert.equal(parsePaise(value), expected);
  }
});

test("reject malformed and excessive precision", () => {
  for (const value of ["", "2.", "1.001", "-10", "9e2", "Infinity", "2,100", "NaN", "12345678"]) {
    assert.equal(parsePaise(value), null);
  }
});

test("potential remainder uses the allocation, not the amount of the drop", () => {
  assert.deepEqual(position(30000,19900), {shortfall: 0, remainder: 10100});
  assert.deepEqual(position(22000,19900), {shortfall: 0, remainder: 2100});
  assert.deepEqual(position(19900,19900), {shortfall: 0, remainder: 0});
  assert.deepEqual(position(15000,19900), {shortfall: 4900, remainder: 0});
});

test("all fixture series have dates and positive paise", () => {
  assert.equal(new Set(products.map(p => p.id)).size, products.length);
  for (const product of products) {
    assert.equal(product.prices.length, dates.length - 1);
    assert.ok(product.prices.every(p => p > 0 && Number.isSafeInteger(p)));
  }
});

test("text and button colors meet a 4.5 to 1 contrast target", () => {
  const css = require("node:fs").readFileSync(require.resolve("../docs/preview/style.css"), "utf8");
  const colors = Object.fromEntries([...css.matchAll(/--(\w+): #([\da-f]{6});/g)]
    .map(([,name,value]) => [name,value]));
  const { paper, ink, rose, forest, muted, beige } = colors;
  function luminance(rgb) {
    const channels = rgb.match(/../g).map(hex => parseInt(hex,16) / 255)
      .map(c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4);
    return .2126 * channels[0] + .7152 * channels[1] + .0722 * channels[2];
  }
  for (const [fg,bg] of [[ink,paper], [ink,beige], [rose,beige], [rose,paper], [muted,paper],
    [forest,"ffffff"], [forest,paper], [ink,"f2e9de"], [ink,"f2dfdc"], ["922e1b",paper]]) {
    assert.ok((luminance(bg)+.05) / (luminance(fg)+.05) >= 4.5, `${fg} on ${bg}`);
  }
});

const { makeListings, lookup, windowPoints, analyse } = require("../docs/preview/sample.js");
const { reviewCsv, sampleCsv, csvHeader, applyBatch, instant } = require("../docs/preview/intake.js");

test("known links resolve to the exact seller and unknown inputs never match", () => {
  const listings = makeListings();
  assert.equal(lookup(listings, " https://north-lane.example/mug/?tracking=ignored#top ").id, "mug-2");
  for (const path of ["http://clay-house.example/mug", "https://clay-house.example/mug/other",
    "https://clay-house.example.evil/mug", "http://localhost", "javascript:void(0)"]) {
    assert.equal(lookup(listings, path), undefined);
  }
});

test("seller prices, discount and relative volatility use only the requested window", () => {
  const [clay, north, empty] = makeListings().filter(p => p.productId === "mug");
  const result = analyse(clay.points);
  assert.deepEqual([result.current,result.min,result.max,result.mean,result.change], [30000,30000,36000,33300,-1900]);
  assert.equal(result.percent.toFixed(2), "-5.96");
  assert.equal(result.difference.toFixed(2), "-9.91");
  assert.equal(result.discount.toFixed(2), "33.33");
  assert.equal(result.volatility.toFixed(2), "5.97");
  assert.equal(result.verdict, "Near recorded low");
  assert.equal(analyse(north.points).change, 1000);
  assert.equal(analyse(empty.points), null);
  assert.equal(windowPoints(clay.points, 30).length, 5);
  const week = windowPoints(clay.points, 7);
  assert.equal(week.length, 2);
  assert.equal(analyse(week).verdict, "Insufficient history");
  assert.equal(analyse(week).mean, 30950);
  assert.equal(analyse(week).volatility.toFixed(2), "3.07");
});

test("withhold undefined metrics and handle flat or sparse observations", () => {
  const single = analyse([{price: 14300}]);
  for (const key of ["percent","change","volatility","discount"]) assert.equal(single[key], null);
  assert.equal(analyse([{price: 0},{price: 100, mrp: 0}]).percent, null);
  assert.equal(analyse([{price: 150},{price: 150}]).volatility, 0);
  assert.deepEqual(windowPoints([], 30), []);
});

test("historical thresholds give precedence to the low and require five points", () => {
  const verdict = values => analyse(values.map(price => ({price}))).verdict;
  assert.equal(verdict([100,130,150,100]), "Insufficient history");
  assert.equal(verdict([100,105,106,107,102]), "Near recorded low");
  assert.equal(verdict([100,105,110,110,105]), "Near historical average");
  assert.equal(verdict([100,105,110,110,150]), "Above historical average");
  assert.equal(verdict([100,150,150,150,105]), "Below historical average");
});

test("CSV import is reviewed first, sorted, source labelled and safe to retry", () => {
  const listings = makeListings();
  const mug = listings.find(p => p.id === "mug");
  const input = sampleCsv + "\nSpeckled mug,Clay House,342.05,,INR,unknown,2026-11-10T12:30:00+05:30";
  const batch = reviewCsv(input, listings, parsePaise);
  assert.equal(mug.points.length, 6);
  assert.equal(applyBatch(batch), 3);
  assert.equal(mug.points.length, 8);
  assert.deepEqual(mug.points[2], {price:34205, mrp:null, stock:"unknown", time:Date.UTC(2026,10,10,7), source:"CSV"});
  assert.deepEqual(reviewCsv(input, listings, parsePaise).duplicates, [2,3,4]);
  assert.equal(instant("2026-12-06T15:30:00+05:30"), Date.UTC(2026,11,6,10));
});

test("invalid batches cannot partially write and distinguish conflicts from duplicates", () => {
  const listings = makeListings();
  const row = sampleCsv.split("\n")[1];
  const data = [row, row, row.replace("295","296"), row.replace("Clay House","unknown"),
    row.replace("295","0"), row.replace("450","-1"), row.replace("INR","USD"),
    row.replace("in_stock","n/a"), row.replace("12-10","02-30"), row.slice(0,-1), row.replace("2026","2999")];
  const batch = reviewCsv([csvHeader, ...data].join("\r\n"), listings, parsePaise);
  assert.deepEqual(batch.duplicates, [3]);
  assert.equal(batch.errors.length, 9);
  assert.match(batch.errors[0], /Row 4 .*Conflicting/);
  assert.equal(applyBatch(batch), 0);
  assert.equal(listings.find(l => l.id === "mug").points.length, 6);
});

test("CSV boundaries reject malformed, oversized and ambiguous data", () => {
  const listings = makeListings();
  const row = sampleCsv.split("\n")[1];
  for (const data of ["", "other\nx", csvHeader, csvHeader + "\n", "x".repeat(65537),
    `${csvHeader}\n${(row + "\n").repeat(101)}`, `${csvHeader}\n"unexpected",`]) {
    assert.ok(reviewCsv(data, listings, parsePaise).errors.length);
  }
  const mug = listings.find(item => item.id === "mug");
  assert.match(reviewCsv(sampleCsv, [...listings, mug], parsePaise).errors[0], /ambiguous/);
});
