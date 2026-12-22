"""Review-UI-4 browser test: three display defects found by walking the live page as a first-time user on a phone.

Owner instruction (22 Dec): open the live Foodscan as a first-time user on a phone, write the critique, fix what it
finds. Display only: the engine result, the safety wording and the phone photo reader are untouched.

Findings covered here:
1. The result card is a grid, so each child's own margins were added to the grid gap and left a ~43 px hole under
   "What this means" (and uneven spacing through the card).
2. After Analyse the page scrolls the result to the top on a phone, and the card only said "This is the result for the
   last text you analysed" - the analysed text itself was off-screen, so the result could not be tied to its list.
3. The additive-code block counted its own bookkeeping at the reader ("2 codes found: 2 with a usable decision rule,
   0 without").
"""
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = r"""
const {chromium}=require('playwright');const http=require('http'),fs=require('fs');
const dist=process.argv[2];
const CUT='Ingredients: Sugar, refined wheat flo';
const CODES='Ingredients: Whole wheat flour (atta), edible vegetable oil (palmolein), salt, sugar, raising agent (INS 500(ii)), emulsifier (INS 322).';
const srv=http.createServer((q,r)=>{r.end(fs.readFileSync(dist+'/index.html'))});
srv.listen(0,async()=>{const b=await chromium.launch();const out={};
const p=await b.newPage({viewport:{width:390,height:844}});
await p.goto('http://127.0.0.1:'+srv.address().port);
await p.fill('#label-text',CUT);await p.click('#analyse');await p.waitForTimeout(700);
out.source=await p.locator('#result .result-source').innerText();
out.gap=await p.evaluate(()=>{
  const means=document.querySelector('#result .what-means');
  const next=means && means.nextElementSibling;
  if(!next) return -1;
  return Math.round(next.getBoundingClientRect().top-means.getBoundingClientRect().bottom);
});
await p.fill('#label-text',CODES);await p.click('#analyse');await p.waitForTimeout(700);
await p.locator('#result details.more > summary').click();await p.waitForTimeout(300);
out.codes=await p.locator('#result details.more').innerText();
await b.close();srv.close();console.log(JSON.stringify(out));});
"""


def test_review_ui_4_phone_display_defects():
    dist = ROOT / "web_preview" / "dist"
    if not (dist / "index.html").exists():
        pytest.skip("build web_preview first")
    probe = subprocess.run(["node", "-e", "require('playwright')"], cwd=ROOT / "tests" / "js", capture_output=True)
    if probe.returncode:
        pytest.skip("needs playwright")
    f = ROOT / "tests" / "_review4_tmp.js"
    f.write_text(SCRIPT)
    try:
        r = subprocess.run(["node", str(f), str(dist)], capture_output=True, text=True, timeout=120)
    finally:
        f.unlink()
    assert r.returncode == 0, r.stderr[-600:]
    o = json.loads(r.stdout.strip().splitlines()[-1])

    # 1. the card is spaced by its grid gap only: no 40+ px hole between two paragraphs
    assert 0 <= o["gap"] <= 22, o["gap"]

    # 2. the card says which list it belongs to, not just that it is "the last text"
    assert "refined wheat flo" in o["source"], o["source"]
    assert o["source"].startswith("This is the result for:")

    # 3. the additive block talks about the codes, not about its own bookkeeping
    assert "additive codes found" in o["codes"] or "additive code found" in o["codes"], o["codes"]
    assert "with a usable decision rule" not in o["codes"]
