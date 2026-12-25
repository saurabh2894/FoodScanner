const assert = require("node:assert/strict");
const fs = require("node:fs");
const http = require("node:http");
const path = require("node:path");
const { chromium } = require("playwright");

const dist = path.resolve(__dirname, "../../web_preview/dist");

async function assertCredit(page) {
  const credit = page.locator("footer p").filter({ hasText: "Built by Saurabh Sharma" });
  assert.equal(await credit.count(), 1);
  assert.deepEqual(await credit.locator("a").evaluateAll((as) => as.map((a) => [
    a.textContent.trim(), a.getAttribute("href"), a.target, a.rel,
  ])), [
    ["Saurabh Sharma", "https://github.com/saurabh2894", "_blank", "noopener"],
    ["Portfolio", "https://portfolio-sepia-iota-22.vercel.app/", "_blank", "noopener"],
  ]);
}

async function main() {
  const mode = process.argv[2];
  const browser = await chromium.launch({ executablePath: process.env.FOODSCAN_BROWSER });
  const server = http.createServer((request, response) => {
    const file = path.join(dist, decodeURIComponent(new URL(request.url, "http://localhost").pathname));
    const resolved = path.resolve(file);
    if (!resolved.startsWith(dist + path.sep) && resolved !== path.join(dist, "index.html")) {
      response.writeHead(404).end();
      return;
    }
    fs.readFile(resolved, (error, contents) => {
      if (error) response.writeHead(404).end();
      else response.end(contents);
    });
  });
  try {
    await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
    const page = await browser.newPage();
    if (mode === "recent-reason") await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(`http://127.0.0.1:${server.address().port}/index.html`);
    if (mode === "footer-and-examples") {
      await assertCredit(page);

      assert.deepEqual(await page.locator("[data-example]").allTextContents(), [
        "Biscuit (group 4)", "Pickle (group 3)", "Atta (group 1)",
        "Jam with pectin (no group)", "Cut-off list (no group)",
      ]);
      await page.locator('[data-example="biscuit"]').click();
      assert.match(await page.locator("#result h2").textContent(), /NOVA group 4/);
      await assertCredit(page);
    } else if (mode === "recent-reason") {
      await page.fill("#label-text", "Ingredients: Sugar, salt.");
      await page.click("#analyse");
      const reason = await page.locator("#result .classification-reason").textContent();
      assert.equal(reason, "We know the ingredients, but this mix does not fit our rules for group 1, 2 or 3.");
      const recent = page.locator("#recent-row button");
      assert.ok((await recent.textContent()).includes("No group · Ingredients: Sugar, salt. · " + reason));
      assert.equal(await recent.evaluate((button) => getComputedStyle(button).whiteSpace), "nowrap");
      const overflow = await page.evaluate(() => ({
        scroll: document.documentElement.scrollWidth,
        client: document.documentElement.clientWidth,
        chipRight: Math.round(document.querySelector("#recent-row button").getBoundingClientRect().right),
        rowRight: Math.round(document.querySelector("#recent-row").getBoundingClientRect().right),
      }));
      assert.equal(overflow.scroll, overflow.client);
      assert.ok(overflow.chipRight <= overflow.rowRight);
    } else {
      throw new Error(`unknown test mode: ${mode}`);
    }
  } finally {
    await new Promise((resolve) => server.close(resolve));
    await browser.close();
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
