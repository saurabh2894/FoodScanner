const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { chromium } = require("playwright");

async function main() {
  const cases = JSON.parse(fs.readFileSync(0, "utf8"));
  const html = fs.readFileSync(path.resolve(__dirname, "../../web_preview/dist/index.html"), "utf8");
  const browser = await chromium.launch({ executablePath: process.env.FOODSCAN_BROWSER });
  try {
    const page = await browser.newPage();
    await page.setContent(html);
    for (const [text, expected, expectedDriver] of cases) {
      await page.fill("#label-text", text);
      await page.click("#analyse");
      const actual = await page.locator("#result").evaluate((result) => [
        result.querySelector(".scale").getAttribute("aria-label"),
        result.querySelector(".classification-reason")?.textContent ?? null,
        [...result.querySelectorAll(".ingredient-name")].map((name) => [
          name.textContent, name.parentElement.querySelector(".ingredient-quantity")?.textContent ?? null,
        ]),
        result.querySelector(".coverage-caption")?.textContent ?? null,
      ]);
      if (expectedDriver) {
        const drivers = page.locator("#result h3").filter({ hasText: /^What drove this group$/ }).locator("..");
        const driver = drivers.locator("li").first();
        assert.deepEqual(
          [await driver.locator(".driver-name").textContent(),
            await driver.locator(".ingredient-quantity").textContent()],
          expectedDriver, text,
        );
      }
      const caption = actual.pop();
      assert.deepEqual(actual, [expected.level, expected.reason, expected.ingredients], text);
      const { words, whole_list, list_share, assessed } = expected.coverage;
      if (!words.in_list) {
        assert.equal(caption, null, text);
        continue;
      }
      const extent = whole_list ? "the whole list" : "part of the list";
      assert.ok(caption.startsWith(`We read ${words.in_list} words as ingredients, which is ${extent}.`), text);
      if (!whole_list && list_share < 0.995) {
        assert.ok(caption.includes(`about ${Math.round(list_share * 100)}% of the words after the heading.`), text);
      }
      if (words.not_read) assert.ok(caption.includes(`We did not read ${words.not_read} words.`), text);
      if (expected.answered && assessed.not_assessed) {
        assert.ok(caption.includes(`${assessed.not_assessed} of ${assessed.items} items are not fully assessed.`), text);
      } else {
        assert.doesNotMatch(caption, /fully assessed/, text);
      }
    }
  } finally {
    await browser.close();
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
