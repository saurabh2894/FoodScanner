// Deterministic photo reads with a stub reader; the built page is served locally.
const { chromium } = require("playwright");
const assert = require("assert");
const fs = require("fs");
const http = require("http");
const path = require("path");
const root = path.resolve(__dirname, "../..");
const dist = path.join(root, "web_preview/dist");
const hindi = "सामग्री: चावल, नमक, चीनी और अन्य सामग्री";
const message = "This label is in Hindi, not English. Choose Hindi as the label language above and read the photo again.";
const note = "The Hindi text was read. This version has no Hindi ingredient rules yet, so it gives no group for Hindi terms.";

(async () => {
  const server = http.createServer((req, res) => {
    const file = path.join(dist, new URL(req.url, "http://localhost").pathname);
    fs.readFile(file === dist + "/" ? path.join(dist, "index.html") : file, (err, data) => {
      res.statusCode = err ? 404 : 200;
      res.end(err ? "missing" : data);
    });
  });
  await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
  const browser = await chromium.launch(process.env.FOODSCAN_BROWSER ? { executablePath: process.env.FOODSCAN_BROWSER } : {});
  try {
    async function read(text, lang, prior) {
      const page = await browser.newPage();
      const requests = [];
      page.on("request", r => requests.push(r.url()));
      await page.addInitScript(text => {
        window.__langs = [];
        const stub = { createWorker: async lang => {
          window.__langs.push(lang);
          return { recognize: async () => ({ data: { text } }), terminate: async () => {} };
        } };
        Object.defineProperty(window, "Tesseract", { configurable: true, get: () => stub, set: () => {} });
      }, text);
      await page.goto("http://127.0.0.1:" + server.address().port + "/index.html");
      assert.deepEqual(await page.evaluate(() => window.__langs), []);
      assert(!requests.some(url => /(?:eng|hin)\.traineddata/.test(url)));
      if (prior) await page.locator("#label-text").fill(prior);
      await page.click("#tab-photo");
      if (lang) await page.selectOption("#label-language", lang);
      await page.setInputFiles("#photo", path.join(root, "tests/fixtures/millet_puff_label.jpg"));
      await page.click("#photo-analyse");
      await page.waitForFunction(() => {
        const t = document.querySelector("#photo-status").textContent;
        return t.startsWith("Done") || t.startsWith("We cannot read") || t.startsWith("This label is in Hindi");
      });
      assert.deepEqual(await page.evaluate(() => window.__langs), [lang || "eng"]);
      return page;
    }
    let page = await read(hindi);
    assert((await page.locator("#result").innerText()).includes(message));
    assert.equal(await page.locator("#result .scale").count(), 0);
    assert.equal(await page.locator("#label-text").inputValue(), hindi);
    assert.equal(await page.locator("#photo-text").inputValue(), hindi);
    await page.close();

    page = await read(hindi, "eng", "Ingredients: Rice, salt.");
    assert.equal(await page.locator("#label-text").inputValue(), "Ingredients: Rice, salt.");
    await page.getByRole("button", { name: "Use the text we read" }).click();
    assert.equal(await page.locator("#label-text").inputValue(), hindi);
    await page.close();

    page = await read("अ".repeat(7) + " Ingredients: Rice, salt.");
    assert(!(await page.locator("#result").innerText()).includes(message));
    await page.close();
    page = await read("अ".repeat(8) + "a".repeat(40));
    assert(!(await page.locator("#result").innerText()).includes(message));
    await page.close();
    page = await read("अ".repeat(8) + "a".repeat(39));
    assert((await page.locator("#result").innerText()).includes(message));
    await page.close();

    page = await read(hindi, "hin");
    assert((await page.locator("#result").innerText()).includes(note));
    assert(!(await page.locator("#result").innerText()).includes(message));
    assert.equal(await page.locator("#result .scale [data-on=true]").count(), 0);
    await page.close();
    page = await read("Ingredients: Sugar, maltodextrin.", "hin");
    assert((await page.locator("#result").innerText()).includes(note));
    assert.equal(await page.locator('#result .step[data-n="4"][data-on="true"]').count(), 1);
    await page.close();
    page = await read("Ingredients: Sugar, maltodextrin, नमक.", "hin");
    assert((await page.locator("#result").innerText()).includes(note));
    assert.equal(await page.locator('#result .step[data-n="4"][data-on="true"]').count(), 1);
    await page.close();
  } finally {
    await browser.close();
    server.close();
  }
})().catch(error => { console.error(error); process.exit(1); });
