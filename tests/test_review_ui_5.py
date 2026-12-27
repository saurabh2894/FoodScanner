"""Review-UI-5 browser test: details-panel wording that only describes how the tool is built.

Owner instruction (22 Dec): remove the internal bookkeeping a user cannot act on, keep every fact that changes what
they do, no result change and no safety wording change. Copy only: the two role-note sentences live in roles.py and
foodscan.js, which must agree (the parity gate compares role_notes), and the item sentences live in the page's
explanation helper.
"""
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = r"""
const {chromium}=require('playwright');const http=require('http'),fs=require('fs');
const dist=process.argv[2];
const LIST='Ingredients: Whole wheat flour (atta), edible vegetable oil (palmolein), salt, sugar, raising agent (INS 500(ii)), emulsifier (INS 322), zorbium.';
const srv=http.createServer((q,r)=>{r.end(fs.readFileSync(dist+'/index.html'))});
srv.listen(0,async()=>{const b=await chromium.launch();const out={};
const p=await b.newPage({viewport:{width:390,height:844}});
await p.goto('http://127.0.0.1:'+srv.address().port);
await p.fill('#label-text',LIST);await p.click('#analyse');await p.waitForTimeout(800);
out.headline=await p.locator('#result h2').first().innerText();
await p.locator('#result details.more > summary').click();await p.waitForTimeout(300);
out.details=await p.locator('#result details.more').innerText();
out.unassessedBlocks=await p.locator('#result .unassessed-block').count();
out.mainLandmark=await p.locator('main').count();
out.resultRegion=await p.evaluate(()=>{const r=document.getElementById('result');return r.getAttribute('role')+'|'+r.getAttribute('aria-label');});
out.roleChipsFirstRow=await p.evaluate(()=>{const r=document.querySelectorAll('#result .ins .ins-row')[0];return r?r.querySelectorAll('.role').length:-1;});
out.card=await p.locator('#result').innerText();
await p.fill('#label-text','Ingredients: maltodextrin, glucose syrup.');
await p.click('#analyse');
out.sources=await p.locator('#result .driver-evidence .src').allTextContents();
await p.fill('#label-text','Ingredients: rice, preservative.');
await p.click('#analyse');
out.uncited=await p.locator('#result .driver-evidence .src').allTextContents();
await p.fill('#label-text','Ingredients: sugar, wheat flour, palm oil, emulsifier (INS 322 or INS 471), salt, raising agent (INS 500).');
await p.click('#analyse');
out.joinedHeadline=await p.locator('#result h2').first().innerText();
await p.locator('#result details.more > summary').click();
out.joinedDrivers=await p.locator('#result .driver-name').allTextContents();
out.joinedRows=await p.locator('#result .ins-row').allTextContents();
out.joinedOverflow=await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth);
await b.close();srv.close();console.log(JSON.stringify(out));});
"""


def test_review_ui_5_details_wording():
    dist = ROOT / "web_preview" / "dist"
    if not (dist / "index.html").exists():
        pytest.skip("build web_preview first")
    probe = subprocess.run(["node", "-e", "require('playwright')"], cwd=ROOT / "tests" / "js", capture_output=True)
    if probe.returncode:
        pytest.skip("needs playwright")
    f = ROOT / "tests" / "_review5_tmp.js"
    f.write_text(SCRIPT)
    try:
        r = subprocess.run(["node", str(f), str(dist)], capture_output=True, text=True, timeout=120)
    finally:
        f.unlink()
    assert r.returncode == 0, r.stderr[-600:]
    o = json.loads(r.stdout.strip().splitlines()[-1])
    d = o["details"]

    # the result itself must not move: same group, same verdict
    assert o["headline"].startswith("NOVA group 4")

    # bookkeeping about how the tool is built is gone
    for gone in ("This tool counts", "research/02", "Project research notes",
                 "does not fully assess this item", "needs a decision rule with a source"):
        assert gone not in d, gone

    # the facts that change what a reader does stay: the source, the group-4 link, the plain gap sentence
    assert "Our own rule notes, not an outside source" in d
    assert "So naming it on the label counts towards Group 4." in d
    assert "We do not know this word yet, so we could not judge it." in d
    assert "This is not proof of ultra-processing" in o["card"] or "not about health or safety" in o["card"]

    # review-ui-6: one word, shown once. On an answered result the unknown word was listed twice - under "Still not
    # fully assessed" and again under "Items we could not judge". The second listing is gone.
    assert o["unassessedBlocks"] == 0, o["unassessedBlocks"]
    assert o["details"].count("We do not know this word yet") == 1, o["details"].count("We do not know this word yet")

    # review-ui-6: "What drove this group" listed the same ingredient twice (its marker class, then its code name).
    # One ingredient, one line, both reasons on it.
    assert o["details"].count("emulsifier (INS 322):") == 1, o["details"].count("emulsifier (INS 322):")

    # review-ui-7: the additive block repeated the role as a chip beside a heading that already said it, and two headings
    # were written for a developer ("Additive codes (INS numbers)", "Raw text analysed").
    assert o["roleChipsFirstRow"] == 0, o["roleChipsFirstRow"]
    low = o["details"].lower()      # the section headings render in capitals through CSS
    assert "additives on the label" in low and "additive codes (ins numbers)" not in low
    assert "the label text we read" in low and "raw text analysed" not in low

    # review-ui-8: the source line used to be the raw mapping text cut at 48 characters.
    assert "our own mapping; names and numbers from wikidata" in low
    assert "project-maintained classification mapping" not in low
    assert o["sources"] == [
        "Our own rule notes, not an outside source",
        "https://creativecommons.org/licenses/by/4.0/",
    ]
    assert o["uncited"] == ["No open source we can cite for this word, so it stays uncertain."]

    phrase = "emulsifier (INS 322 or INS 471)"
    assert o["joinedHeadline"].startswith("NOVA group 4")
    assert not o["joinedOverflow"]
    assert phrase in o["joinedDrivers"]
    for code in ("322", "471"):
        row = next(row for row in o["joinedRows"] if row.startswith("INS " + code))
        assert f'Declared on the label as: "{phrase}".' in row
    raising_row = next(row for row in o["joinedRows"] if row.startswith("INS 500"))
    assert 'Declared on the label as: "raising agent".' in raising_row

    # review-ui-9: a page-level landmark for screen readers, and a labelled result region
    assert o["mainLandmark"] == 1, o["mainLandmark"]
    assert o["resultRegion"] == "region|Result", o["resultRegion"]
