const { chromium } = require("playwright");
const fs = require("fs");
const assert = require("assert");
(async () => {
  const b = await chromium.launch(
    process.env.FOODSCAN_BROWSER ? { executablePath: process.env.FOODSCAN_BROWSER } : {},
  );
  const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  const checks = [];
  const ok = (v, n) => {
    checks.push({ name: n, passed: !!v });
    assert(v, n);
  };
  await p.addInitScript(() => {
    window.__reads = [];
    window.__stops = 0;
    const stub = {
      createWorker: async () => ({
        recognize: () => new Promise((resolve) => window.__reads.push({ resolve, done: false })),
        terminate: async () => {
          window.__stops++;
        },
      }),
    };
    Object.defineProperty(window, "Tesseract", { configurable: true, get: () => stub, set: () => {} });
  });
  await p.goto(process.argv[2]);
  const text = () => p.locator("#result").innerText();
  const value = () => p.locator("#label-text").inputValue();
  const setfile = () => p.setInputFiles("#photo", process.argv[3]);
  const source = () => p.locator("#result .result-source").innerText();
  const photoSource = "This is the result for the text we read from this photo.";
  ok((await text()) === "" && (await value()) === "", "page starts empty with no result");
  await p.click("[data-example=biscuit]");
  const original = await text(),
    biscuit = await value(),
    label = await source();
  ok(
    original.includes("NOVA group 4") &&
      label.includes('This is the result for: "Ingredients: Refined wheat flour'),
    "example identifies pasted biscuit text",
  );
  await p.click("#tab-photo");
  ok((await text()) === original && (await source()) === label, "photo tab keeps the labelled paste result");
  await setfile();
  await p.waitForFunction(() => document.getElementById("photo-preview").naturalWidth > 0);
  ok(
    (await text()) === original && (await source()) === label,
    "unread selection does not claim the paste result",
  );
  await p.screenshot({ path: process.argv[4] + "/selected-photo-no-stale-result.png", fullPage: true });
  await p.click("#tab-text");
  ok((await text()) === original, "returning to paste preserves its result");
  await p.click("#tab-photo");
  ok((await source()) === label, "unread photo still shows the paste source");
  await p.click("#photo-analyse");
  await p.waitForFunction(() => window.__reads.length > 0);
  const answer = "Ingredients: Organic Whole Wheat Flour.";
  for (let i = 0; i < 35; i++) {
    await p.evaluate((t) => {
      for (const x of window.__reads)
        if (!x.done) {
          x.done = true;
          x.resolve({ data: { text: t } });
        }
    }, answer);
    await p.waitForTimeout(100);
    if ((await p.locator("#photo-status").innerText()).startsWith("Done")) break;
  }
  ok((await p.locator("#photo-status").innerText()).startsWith("Done"), "mocked photo run finishes");
  ok((await source()) === photoSource, "completed photo identifies its source");
  ok((await text()).includes("NOVA group 1"), "photo uses its own OCR text");
  ok((await value()) === biscuit, "photo does not overwrite existing paste");
  await p.getByRole("button", { name: "Use the text we read" }).click();
  assert.strictEqual(
    await p.locator("#photo-status").innerText(),
    "Done. The result is above. The text we read is in the Paste tab, where you can edit it. If you change the text, press Analyse again.",
    "handoff identifies the existing result and only requests reanalysis after an edit",
  );
  await p.click("#tab-text");
  ok((await source()) === photoSource, "OCR handoff keeps the photo attribution until reanalysis");
  ok((await value()) === answer, "explicit handoff copies the OCR text");
  await p.click("#analyse");
  ok((await source()) === `This is the result for: "${answer}"`, "paste reanalysis identifies the exact text");
  const pasteOwn = await text();
  await p.click("#tab-photo");
  ok((await source()) === photoSource, "photo result remains attached to its own tab");
  await setfile();
  ok((await text()) === "", "reselecting photo removes its previous result");
  await p.dispatchEvent("#photo", "cancel");
  ok((await text()) === "", "synthetic cancel cannot restore a previous result");
  await p.click("#tab-text");
  ok((await text()) === pasteOwn, "photo replacement does not destroy paste result");
  await p.click("#tab-photo");
  const before = await p.evaluate(() => window.__reads.length);
  await p.click("#photo-analyse");
  await p.waitForFunction((n) => window.__reads.length > n, before);
  await p.click("#tab-text");
  const edited = "Ingredients: Maltodextrin, Rice, Salt.";
  await p.fill("#label-text", edited);
  await p.locator("#result .result-source").getByText(edited, { exact: false }).waitFor({ timeout: 5000 });
  ok((await source()) === `This is the result for: "${edited}"`, "live analysis follows edited text");
  await p.click("#analyse");
  ok((await text()).includes("NOVA group 4"), "new pasted text is independently analysed");
  const current = await text();
  await p.evaluate(() => {
    for (const x of window.__reads)
      if (!x.done) {
        x.done = true;
        x.resolve({ data: { text: "Ingredients: Rice, Sugar, Rice, Sugar." } });
      }
  });
  await p.waitForTimeout(400);
  ok((await text()) === current, "cancelled background photo cannot overwrite current paste result");
  ok(
    (await value()) === "Ingredients: Maltodextrin, Rice, Salt.",
    "cancelled background photo cannot overwrite edited text",
  );
  await p.click("#tab-photo");
  ok((await text()) === current, "cancelled background photo cannot resurrect a photo result");
  ok((await p.evaluate(() => window.__stops)) >= 2, "finished and cancelled readers were released");
  await p.setInputFiles("#photo", []);
  ok(
    (await text()) === current && (await source()) === `This is the result for: "${edited}"`,
    "removing photo preserves only the current paste result",
  );
  fs.writeFileSync(
    process.argv[4] + "/result-source-controls.json",
    JSON.stringify({ mode: "deterministic mocked OCR, not real photo OCR", checks }, null, 2) + "\n",
  );
  console.log(checks.length + " source-provenance checks passed");
  await b.close();
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
