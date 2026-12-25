"""Opt-in Hindi OCR and the English-reader language hold."""
import ast
import os
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = (ROOT / "web_preview/template.html").read_text(encoding="utf-8")


def test_fetch_includes_hindi_model():
    tree = ast.parse((ROOT / "scripts/fetch_tesseract_assets.py").read_text())
    values = {node.targets[0].id: ast.literal_eval(node.value)
              for node in tree.body if isinstance(node, ast.Assign)
              and isinstance(node.targets[0], ast.Name)
              and node.targets[0].id in {"PACKAGES", "WANTED"}}
    assert "@tesseract.js-data/hin@1.0.0" in values["PACKAGES"]
    assert ("tesseract.js-data-hin-1.0.0.tgz", "package/4.0.0_best_int/hin.traineddata.gz",
            "hin.traineddata.b64.txt") in values["WANTED"]


def test_worker_serves_both_models_and_preserves_missing_response():
    if not shutil.which("node"):
        pytest.skip("needs node")
    script = r"""
const vm = require("vm"), fs = require("fs"), assert = require("assert");
let calls = [], missing = false;
const self = { location: { href: "https://example.test/tess/worker-boot.js" },
  fetch: async (url) => {
    calls.push(String(url));
    if (missing && String(url).includes("hin.traineddata.b64.txt")) return new Response("", {status: 404});
    return new Response("YWJj\n");
  } };
vm.runInNewContext(fs.readFileSync(process.argv[1], "utf8"),
  {self, URL, Response, Uint8Array, atob, importScripts: () => {}});
(async () => {
  let r = await self.fetch("https://example.test/tess/lang/eng.traineddata.gz?x=1");
  assert.equal(await r.text(), "abc");
  r = await self.fetch("https://example.test/tess/lang/hin.traineddata.gz");
  assert.equal(await r.text(), "abc");
  missing = true;
  r = await self.fetch("https://example.test/tess/lang/hin.traineddata.gz");
  assert.equal(r.status, 500);
  assert.equal(await r.text(), "language data missing: HTTP 404");
  await self.fetch("https://example.test/tess/lang/fra.traineddata.gz");
  assert.deepEqual(calls, ["https://example.test/tess/eng.traineddata.b64.txt",
    "https://example.test/tess/hin.traineddata.b64.txt", "https://example.test/tess/hin.traineddata.b64.txt",
    "https://example.test/tess/lang/fra.traineddata.gz"]);
})().catch(e => { console.error(e); process.exit(1); });
"""
    subprocess.run(["node", "-e", script, str(ROOT / "web_preview/worker-boot.js")], check=True)


class LanguageSelect(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_select = False
        self.options = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "select" and attrs.get("id") == "label-language":
            self.in_select = True
        elif tag == "option" and self.in_select:
            self.options.append(attrs)

    def handle_endtag(self, tag):
        if tag == "select":
            self.in_select = False


def test_template_and_notice():
    parser = LanguageSelect()
    parser.feed(TEMPLATE)
    assert parser.options == [{"value": "eng", "selected": None}, {"value": "hin"}]
    assert 'for="label-language"' in TEMPLATE
    assert "Hindi downloads a second text reader the first time you use it." in TEMPLATE
    assert "Fill the frame with the ingredient panel, flat and well lit. The reader reads English labels. Choose Hindi above if the label is in Hindi." in TEMPLATE
    assert r"[\u0900-\u097f]" in TEMPLATE
    assert "This label is in Hindi, not English. Choose Hindi as the label language above and read the photo again." in TEMPLATE
    notice = (ROOT / "NOTICE").read_text(encoding="utf-8")
    assert "hin.traineddata" in notice and "@tesseract.js-data/hin" in notice


def test_photo_language_behaviour():
    if not shutil.which("node") or not (ROOT / "web_preview/dist/index.html").exists():
        pytest.skip("needs node and a built web_preview/dist")
    if not (ROOT / "node_modules/playwright").exists():
        pytest.skip("needs playwright")
    subprocess.run(["node", str(ROOT / "tests/js/label_language_1.js")],
                   cwd=ROOT, env=os.environ.copy(), check=True, timeout=120)
