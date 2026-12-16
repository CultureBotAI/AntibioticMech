// Browser verification for the AntibioticMech tree, 2026-12-15. Input: local or hosted Pages base URL.
// Reports counts and a tested record after checking the published category memberships and destinations.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { chromium } = require("playwright");

async function check(browser, base, width, checkLocalFiles) {
  const page = await browser.newPage({viewport: {width, height: 850}});
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  try {
    const response = await page.request.get(new URL("browse-index.json", base).href);
    assert.ok(response.ok());
    const records = (await response.json()).map(row => ({
      id: row[8].split(" ")[0], label: row[0], group: row[6].toLowerCase().replaceAll("_", " "), category: row[4] === "—" ? "Unassigned structural class" : row[4], page: row[2] + "/" + row[1] + ".html",
    }));
    assert.equal(new Set(records.map(row => row.id)).size, records.length);
    const counts = new Map();
    for (const row of records) {
      if (checkLocalFiles) assert.ok(fs.existsSync(path.join(__dirname, "../../pages", row.page)), row.page);
      const route = new URLSearchParams({group: row.group, category: row.category}).toString();
      counts.set(route, (counts.get(route) || 0) + 1);
    }
    await page.goto(new URL("index.html", base).href);
    await page.getByRole("link", {name: "Explore the compound tree"}).click();
    await page.locator(".mt-chart-link").first().waitFor();
    const actual = await page.locator(".mt-category").evaluateAll(links => links.map(link => [
      link.hash.slice(1), Number(link.querySelector(".mt-count").textContent.replaceAll(",", "")),
    ]));
    assert.equal(actual.length, counts.size);
    assert.deepEqual(new Map(actual), counts);
    const row = records[0];
    const lookup = page.getByRole("textbox", {name: "Open a record by ID"});
    await lookup.fill(row.id);
    await lookup.press("Enter");
    const full = page.getByRole("link", {name: "Open full record"});
    await full.waitFor();
    assert.equal(await page.locator(".mt-primary-id").textContent(), row.id);
    const selected = page.url();
    const target = new URL(row.page, base).href;
    assert.equal(await full.getAttribute("href"), target);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    const [nativeResponse] = await Promise.all([
      page.waitForResponse(response => response.url() === target && response.request().isNavigationRequest()),
      page.waitForURL(target), full.click(),
    ]);
    assert.ok(nativeResponse.ok(), target);
    assert.ok((await page.locator("h1").textContent()).includes(row.label));
    await page.goBack();
    await full.waitFor();
    assert.equal(page.url(), selected);
    await page.reload();
    await full.waitFor();
    assert.equal(await page.locator(".mt-primary-id").textContent(), row.id);
    assert.deepEqual(errors, []);
    console.log(width + "px: " + records.length + " indexed records, " + counts.size
      + " category counts and " + row.id + " HTTP navigation verified."
      + (checkLocalFiles ? " All indexed files exist in the local build." : ""));
  } finally { await page.close(); }
}
async function main() {
  const base = new URL(process.argv[2]);
  if (!base.pathname.endsWith("/")) base.pathname += "/";
  const checkLocalFiles = process.argv.includes("--local-files");
  const browser = await chromium.launch({channel: "chrome"});
  try { for (const width of [320, 1280]) await check(browser, base, width, checkLocalFiles); }
  finally { await browser.close(); }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
