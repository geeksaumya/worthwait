"use strict";

const assert = require("node:assert/strict");
const {chromium} = require("playwright");
const {makeListings} = require("../docs/preview/sample.js");
const data = require("../app/fixtures.json");
const root = process.argv[2];
const capture = process.argv.includes("--screenshots");

// The browser prototype and the opt-in database fixture describe the same observations.
const offers = makeListings();
assert.equal(offers.length, data.flatMap(item => item.stores).length);
for (const item of data) {
  for (const store of item.stores) {
    const original = offers.find(offer => offer.id === store.id);
    for (const field of ["name", "brand", "category", "variant"]) {
      assert.equal(item[field], original[field]);
    }
    assert.equal(store.url, original.url);
    assert.equal(store.seller, original.seller);
    assert.deepEqual(store.prices, original.points.map(point => point.price));
    original.points.forEach((point, index) => {
      assert.equal(point.time, Date.parse(store.first) + index * 7 * 86400000);
      assert.equal(point.mrp, store.mrp);
    });
  }
}

async function journey(browser, width) {
  const page = await browser.newPage({viewport: {width, height: width > 780 ? 900 : 844},
    reducedMotion: "reduce"});
  page.setDefaultTimeout(15000);
  const faults = [];
  page.on("pageerror", error => faults.push(error.message));
  page.on("console", message => {
    if (message.type() === "error") faults.push(message.text());
  });
  page.on("request", req => {
    if (new URL(req.url()).origin !== root) faults.push(req.url());
  });
  const link = name => page.getByRole("link", {name, exact: true});
  const button = name => page.getByRole("button", {name, exact: true});
  const search = page.getByRole("searchbox");
  const matching = text => page.getByText(text).first().waitFor();
  const chart = async expected => {
    await page.locator("canvas").waitFor();
    const values = await page.locator("canvas").evaluate(canvas => {
      const plot = window.Chart.getChart(canvas);
      return plot.data.datasets[0].data.map(point => point.y);
    });
    assert.deepEqual(values, expected);
  };
  async function inspect(name) {
    const excess = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    assert.ok(excess <= 1, name + " overflows by " + excess + " at " + width);
    if (!capture || !["home","product"].includes(name) || ![390,1440].includes(width)) return;
    await page.mouse.move(0,0);
    await page.evaluate(async () => {
      window.scrollTo(0, 0);
      await Promise.all([...document.images].map(image => image.decode()));
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    });
    const device = width === 390 ? "mobile" : "desktop";
    await page.screenshot({path: "docs/screenshots/" + device + "-connected-" + name + ".png",
      fullPage: true, animations: "disabled"});
  }
  await page.goto(root);
  assert.equal(await page.locator(".card").count(), 4);
  await inspect("home");
  await page.keyboard.press("Tab");
  assert.equal(await page.locator(":focus").innerText(), "Skip to content");
  await page.keyboard.press("Enter");
  await page.keyboard.press("Tab");
  assert.equal(await search.evaluate(el => el === document.activeElement), true);
  await search.fill("absent");
  await search.press("Enter");
  await matching("No matching products");
  await link("Clear filters").click();
  await link("Recently added").click();
  await link("Home").click();
  assert.equal(await page.locator(".card").count(), 1);
  await inspect("category");
  await search.fill("MUG");
  await search.press("Enter");
  await matching("Results for");
  await page.locator(".card a").press("Enter");
  await chart([350,340,360,329,319,300]);
  assert.ok((await page.locator(".latest").boundingBox()).y < page.viewportSize().height);
  await matching("Near recorded low");
  assert.deepEqual(await page.locator(".numbers time").allTextContents(), ["6 Dec 2026", "15 Nov 2026"]);
  await inspect("product");
  if (width <= 660) {
    assert.ok((await page.locator(".picker label span").boundingBox()).height < 30);
  }
  await page.locator(".records summary").press("Enter");
  assert.equal(await page.locator(".records tbody tr:visible").count(), 6);
  await inspect("table");
  await link("7 days").press("Enter");
  await chart([319,300]);
  assert.deepEqual(await page.locator(".numbers time").allTextContents(), ["6 Dec 2026", "29 Nov 2026"]);
  await matching("Insufficient history");
  await link("30 days").click();
  await chart([340,360,329,319,300]);
  await link("View North Lane history").click();
  await chart([350,310,320,305,315]);
  await page.locator("#seller").selectOption({label: "Studio Oak"});
  await matching("No recorded prices");
  assert.equal(await page.locator("canvas").count(), 0);
  await inspect("missing");
  await link("Back to search").click();
  await button("a sample retailer link").click();
  assert.equal(await search.inputValue(), "https://clay-house.example/mug");
  await search.press("Enter");
  await chart([350,340,360,329,319,300]);
  assert.ok(!page.url().includes("example"));
  await link("Include shipping").click();
  await matching("No recorded prices");
  await link("Exclude shipping").click();
  await button("Track price").click();
  await button("Set price alert").click();
  await page.locator("#target").fill("0");
  await button("Save alert").click();
  assert.equal(await page.locator("#target").evaluate(input => input.validity.valid), false);
  await page.locator("#target").fill("305.25");
  await button("Save alert").click();
  await link("Alerts").click();
  await matching("Past sample met target");
  await inspect("alert");
  await button("Remove alert").click();
  await link("Watchlist").click();
  await link("Speckled mug · Clay House").click();
  await button("Tracking").click();
  await link("Plan in SaveCart").click();
  await matching("Virtual savings only");
  await page.goto(root + "/watchlist");
  await matching("No saved prices");
  assert.deepEqual(faults, []);
  await page.close();
  console.log(width + "px connected flow passed");
}

async function fallbacks(browser) {
  const page = await browser.newPage({javaScriptEnabled: false});
  await page.goto(root);
  await page.getByRole("searchbox").fill("mug");
  await page.getByRole("searchbox").press("Enter");
  await page.locator(".card a").click();
  await page.locator("summary").first().click();
  assert.equal(await page.locator("tbody tr:visible").count(), 6);
  const detail = page.url();
  await page.close();
  const degraded = await browser.newPage();
  await degraded.route("**/chart.umd.min.js", route => route.abort());
  await degraded.goto(detail);
  await degraded.getByText(/Chart unavailable/).waitFor();
  assert.equal(await degraded.locator("tbody tr:visible").count(), 6);
  await degraded.close();
  console.log("No-script and blocked-chart fallbacks passed");
}

(async () => {
  const browser = await chromium.launch({channel: "chrome", headless: true});
  try {
    if (process.argv.includes("--empty")) {
      for (const width of [390,1440,320,660,768,1024]) {
        const page = await browser.newPage({viewport: {width, height: width > 780 ? 900 : 844}});
        await page.goto(root);
        await page.getByText("No products yet").waitFor();
        assert.equal(await page.locator(".card, [data-example]").count(), 0);
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
        if (capture && [390,1440].includes(width)) {
          const device = width === 390 ? "mobile" : "desktop";
          await page.screenshot({path: "docs/screenshots/" + device + "-catalogue.png", fullPage: true});
        }
        await page.getByRole("searchbox").fill("https://unknown.example/product?private=hidden-secret");
        await page.getByRole("searchbox").press("Enter");
        await page.getByText("Link not in this catalogue").waitFor();
        assert.ok(!page.url().includes("hidden") && !(await page.content()).includes("hidden-secret"));
        await page.close();
      }
      console.log("Unseeded catalogue and link privacy passed at all six widths");
      return;
    }
    for (const width of [390,1440,320,660,768,1024]) await journey(browser, width);
    await fallbacks(browser);
  } finally {
    await browser.close();
  }
})().catch(error => {console.error(error); process.exitCode = 1;});
