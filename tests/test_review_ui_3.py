"""Review-UI-3 browser test: the four first-time-user review items that are display only.

Owner review (17 Dec): when one word is unknown the result should still show what the words we know read, and name the
unknown word; the details panel should not use internal wording or repeat the ingredient status; on a phone the result
should not sit below the fold; the photo tab should not hide the result and should carry a camera cue and an
English-only cue. The list keeps no group (owner decision, option B, 22 Dec): the reading shown is for the known words
only, and the unknown word is named.
"""
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = r"""
const {chromium}=require('playwright');const http=require('http'),fs=require('fs');
const dist=process.argv[2];
const LIST='Ingredients: Oats, dried fruit, sugar, salt, retinyl palmitate.';
const srv=http.createServer((q,r)=>{r.end(fs.readFileSync(dist+'/index.html'))});
srv.listen(0,async()=>{const b=await chromium.launch();const out={};
const p=await b.newPage({viewport:{width:390,height:844}});
await p.goto('http://127.0.0.1:'+srv.address().port);
await p.fill('#label-text',LIST);await p.click('#analyse');await p.waitForTimeout(700);
out.headline=await p.locator('#result h2').first().innerText();
out.known=await p.locator('#result .known-words').count()?await p.locator('#result .known-words').innerText():null;
out.stepsOn=await p.locator('#result .step[data-on="true"]').count();
out.scrollY=await p.evaluate(()=>window.scrollY);
out.resultTop=await p.evaluate(()=>document.getElementById('result').getBoundingClientRect().top);
out.viewportH=await p.evaluate(()=>window.innerHeight);
await p.locator('#result details.more > summary').click();await p.waitForTimeout(300);
out.classificationStatus=await p.locator('#result .classification-status').count();
out.textCompleteness=await p.locator('#result .text-completeness').count();
out.unassessedBlocks=await p.locator('#result .unassessed-block').count();
out.detailsText=await p.locator('#result details.more').innerText();
out.cardText=await p.locator('#result').innerText();
await p.locator('#tab-photo').click();await p.waitForTimeout(300);
out.resultAfterPhotoTab=await p.locator('#result').innerText();
out.takePhoto=await p.locator('#take-photo').count();
out.captureAttr=await p.evaluate(()=>{const el=document.getElementById('photo-camera');return el?el.getAttribute('capture'):null;});
out.photoPaneText=await p.locator('#pane-photo').innerText();
await b.close();srv.close();console.log(JSON.stringify(out));});
"""


def test_review_ui_3_display_items():
    dist = ROOT / "web_preview" / "dist"
    if not (dist / "index.html").exists():
        pytest.skip("build web_preview first")
    probe = subprocess.run(["node", "-e", "require('playwright')"], cwd=ROOT / "tests" / "js", capture_output=True)
    if probe.returncode:
        pytest.skip("needs playwright")
    f = ROOT / "tests" / "_review3_tmp.js"
    f.write_text(SCRIPT)
    try:
        r = subprocess.run(["node", str(f), str(dist)], capture_output=True, text=True, timeout=120)
    finally:
        f.unlink()
    assert r.returncode == 0, r.stderr[-600:]
    o = json.loads(r.stdout.strip().splitlines()[-1])

    # (a) unknown word: no group for the list, but the known words' own reading is shown and no scale step is lit
    assert o["headline"].startswith("Not enough information")
    assert o["stepsOn"] == 0
    assert o["known"] and "read Group" in o["known"] and "not a group for the whole list" in o["known"]
    assert "retinyl palmitate" in o["cardText"]

    # (b) details panel: no internal status lines, no jargon, and the unknown word is not listed a third time
    assert o["classificationStatus"] == 0
    assert o["textCompleteness"] == 0
    assert "of the list region" not in o["detailsText"]
    assert o["unassessedBlocks"] == 0

    # (c) phone: the result is brought into view instead of sitting below the fold
    assert o["scrollY"] > 0 and o["resultTop"] < o["viewportH"] / 2

    # (d) photo tab: the result stays visible, and the pane carries a camera cue and an English-only cue
    assert "Not enough information" in o["resultAfterPhotoTab"]
    assert o["takePhoto"] == 1 and o["captureAttr"] == "environment"
    assert "English" in o["photoPaneText"]
