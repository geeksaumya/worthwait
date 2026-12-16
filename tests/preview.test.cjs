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
