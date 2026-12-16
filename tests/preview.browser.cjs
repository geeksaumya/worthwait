const assert = require("node:assert/strict");
const { pathToFileURL } = require("node:url");
const { mkdir } = require("node:fs/promises");
const { chromium } = require("playwright");

const start = pathToFileURL("docs/preview/index.html").href;
const output = "docs/screenshots";
const saveImages = process.argv.includes("--screenshots");

async function checkFlow(browser, width) {
  const size = {width, height: width > 780 ? 900 : 844};
  const page = await browser.newPage({viewport: size, reducedMotion: "reduce"});
  page.setDefaultTimeout(3500);
  const faults = [];
  page.on("pageerror", error => faults.push(error.message));
  page.on("console", message => {
    if (message.type() === "error") faults.push(message.text());
  });
  page.on("request", request => {
    if (!request.url().startsWith("file:")) faults.push(request.url());
  });
  const link = name => page.getByRole("link", {name, exact: true});
  const button = name => page.getByRole("button", {name, exact: true});
  const heading = name => page.getByRole("heading", {name, exact: true}).waitFor();
  const text = () => page.locator("main").innerText();

  async function inspect(screen) {
    const excess = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    assert.ok(excess <= 1, `${screen} overflow at ${width}px by ${excess}px`);
    if (!saveImages || ![390,1440].includes(width)) return;
    const device = width === 390 ? "mobile" : "desktop";
    await page.mouse.move(0,0);
    // Capture one viewport to avoid stitching artifacts in long screenshots.
    const height = await page.evaluate(() => Math.ceil(document.body.getBoundingClientRect().height));
    await page.setViewportSize({width, height: Math.max(height, size.height)});
    await page.evaluate(async () => {
      window.scrollTo(0,0);
      await Promise.all([...document.images].map(image => image.decode()));
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    });
    await page.screenshot({path:`${output}/${device}-${screen}.png`});
    await page.setViewportSize(size);
  }

  await page.goto(start);
  await heading("Explore products");
  assert.equal(await page.locator(".card").count(), 4);
  assert.ok(await page.evaluate(() => [...document.images].every(image => image.naturalWidth > 0)));
  assert.equal(await page.locator('img[src^="images/"][src$=".webp"]').count(), 5);
  const [artBottom, inputTop] = await page.evaluate(() =>
    [document.querySelector(".scene").getBoundingClientRect().bottom,
      document.querySelector("#search").getBoundingClientRect().top]);
  if (width <= 660) assert.ok(artBottom <= inputTop, `hero overlaps search at ${width}`);
  await inspect("home");

  await button("Audio").click();
  assert.equal(await page.locator(".card").count(), 1);
  const search = page.getByRole("searchbox");
  await search.fill("<b>no matches</b>");
  await search.press("Enter");
  await heading("No matching products");
  await button("Clear filters").click();
  await search.fill("  MuG  ");
  await search.press("Enter");
  await heading("Search results");
  assert.equal(await page.locator(".card").count(), 1);
  await inspect("search");
  await button("Watch Speckled mug").click();
  await link("Watchlist").click();
  await heading("Watchlist");
  assert.equal(await button("Watch Speckled mug").getAttribute("aria-pressed"),"true");
  await inspect("watchlist");
  await page.locator(".card a").press("Enter");
  await heading("Speckled mug");
  await page.locator("summary").click();
  assert.equal(await page.locator("tbody tr").count(), 6);
  assert.match(await text(), /₹333/);
  await page.locator("summary").click();
  await inspect("product");
  await link("Plan in SaveCart").click();
  await heading("Plan your savings");
  const input = page.getByLabel("Amount to set aside (₹)");
  for (const invalid of ["0","-1","1.001","300.01","2e2",""]) {
    await input.fill(invalid);
    await button("Review savings").click();
    assert.match(await page.getByRole("alert").innerText(), /Enter/);
  }
  await input.fill("150.25");
  await input.press("Enter");
  await heading("Review savings");
  assert.match(await text(), /₹150.25 of ₹300/);
  await link("Edit").click();
  await heading("Plan your savings");
  assert.equal(await input.inputValue(),"150.25");
  await button("Review savings").click();
  await link("Cancel").click();
  await heading("Speckled mug");
  await link("History").click();
  await heading("Savings history");
  assert.equal(await page.locator(".item").count(),0);
  await link("Watchlist").click();
  await page.locator(".card a").click();
  await link("Plan in SaveCart").click();
  await heading("Plan your savings");
  await inspect("amount");
  await button("Review savings").click();
  await heading("Review savings");
  const safety = /Virtual savings only\.\s+No money moves\.\s+No bank balance is checked\.\s+Nothing is bought, ordered or delivered\./;
  assert.match(await text(), safety);
  await inspect("review");
  await button("Confirm virtual savings").press("Enter");
  await heading("Virtual savings confirmed");
  assert.match(await text(), safety);
  await button("Preview price drop to ₹199").click();
  assert.match(await text(), /Potential remainder of ₹101/);
  assert.match(await text(), /₹300 set aside/);
  await inspect("confirmation");
  await link("View savings history").click();
  await heading("Savings history");
  assert.equal(await page.locator(".item").count(),1);
  await inspect("history");
  await link("SaveCart").click();
  await heading("SaveCart");
  assert.match(await text(), /₹9,700/);
  await inspect("savecart");
  await link("Admin preview").click();
  await heading("Catalogue admin");
  assert.ok(await button("Import CSV").isDisabled());
  await inspect("admin");

  await page.goto(start);
  await page.reload();
  await page.locator('a[href="#product/mug"]').click();
  await link("Plan in SaveCart").click();
  await input.fill("150");
  await button("Review savings").click();
  await button("Confirm virtual savings").click();
  await button("Preview price drop to ₹199").click();
  assert.match(await text(), /₹49 still needed/);
  await link("SaveCart").click();
  await link("Add to goal").click();
  assert.equal(await input.inputValue(),"49");
  await button("Review savings").click();
  await button("Confirm virtual savings").click();
  await link("View savings history").click();
  await heading("Savings history");
  assert.equal(await page.locator(".item").count(),2);
  await link("Explore").click();
  await page.locator('a[href="#product/tote"]').click();
  await link("Plan in SaveCart").click();
  await input.fill("10.05");
  await button("Review savings").click();
  await button("Confirm virtual savings").click();
  await link("View savings history").click();
  await heading("Savings history");
  assert.match(await page.locator(".item").first().innerText(), /Market tote\s+Entry 3 · ₹10.05/);
  await link("SaveCart").click();
  await heading("SaveCart");
  assert.match(await text(), /₹9,790.95/);
  await link("History").click();
  await heading("Savings history");
  await page.reload();
  await heading("Savings history");
  assert.equal(await page.locator(".item").count(),0);
  assert.deepEqual(faults,[]);
  await page.close();
  console.log(`PASS ${width}px · search, watchlist, chart, validation, edit, cancellation, full/partial savings, drops, history, admin and reset`);
}

async function run() {
  if (saveImages) await mkdir(output,{recursive:true});
  const browser = await chromium.launch({channel: "chrome", args: ["--disable-gpu"]});
  console.log("Chrome", browser.version());
  try {
    for (const width of [1440,390,320,660,768,1024]) await checkFlow(browser,width);
  } finally {
    await browser.close();
  }
}
run().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
