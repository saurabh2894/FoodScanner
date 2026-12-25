"""The no-group card names every blocker without expanding, and names the hinted item once.

Pinned on the L01 label: the hint block names the antioxidant; the sentence under it lists the sprouted grains and the
powders and does not repeat the antioxidant.
"""
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
L01 = ROOT / "evaluation" / "browser_acceptance_18_senior" / "inputs" / "original_multigrain_label.txt"
SCRIPT = r"""
const {chromium}=require('playwright');const fs=require('fs');
const [dist,lists]=[process.argv[1],JSON.parse(process.argv[2])];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});const out=[];
await p.setContent(fs.readFileSync(dist+'/index.html','utf8'));
for(const t of lists){await p.fill('#label-text',t);await p.click('#analyse');
const reason=p.locator('#result .classification-reason');
out.push({open:await p.locator('#result details[open]').count(),card:await p.locator('#result').innerText(),
hint:await p.locator('#result .shopper-summary').innerText(),
all:await p.locator('#result').textContent(),sources:await p.locator('#result .result-sources').innerText(),
notes:await p.locator('#result .pair-note').allInnerTexts(),reason:await reason.count()?await reason.innerText():null});}
await b.close();console.log(JSON.stringify(out));})();
"""


def test_every_blocker_is_on_the_closed_card_and_the_hint_is_named_once():
    dist = ROOT / "web_preview" / "dist"
    if not (dist / "index.html").exists():
        pytest.skip("build web_preview first")
    probe = subprocess.run(["node", "-e", "require('playwright')"], cwd=ROOT / "tests" / "js", capture_output=True)
    if probe.returncode:
        pytest.skip("needs playwright")
    lists = [L01.read_text(encoding="utf-8").strip(), "Ingredients: Rice, pectin (INS 440)."]
    r = subprocess.run(["node", "-e", SCRIPT, str(dist), json.dumps(lists)],
                       cwd=ROOT / "tests" / "js", capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-600:]
    l01, hint_only = json.loads(r.stdout.strip().splitlines()[-1])

    assert l01["open"] == 0
    assert l01["hint"] == "Hints seen, not enough to decide: Antioxidant (Natural Tocopherol)."
    assert l01["reason"] == (
        "We know these names, but nothing we have read says how to group them: Sprouted Ragi, Sprouted Jowar. "
        "We do not know what is in this powder: Date Powder (9%), Banana Powder, Strawberry Powder (5%), Beetroot Powder.")
    assert l01["card"].count("Antioxidant") == 1
    assert l01["sources"] == "Sources: no open source we can cite for this word, so it stays uncertain."
    assert "NOT in research" not in l01["all"]                        # not under Show details either
    assert l01["notes"] == [                                          # innerText of a closed section is empty: these are on the open card
        'We read "Sprouted" as applying to both Sprouted Ragi and Sprouted Jowar.',
        "We read 23.4% as applying to Sprouted Ragi and Sprouted Jowar together, not to each one.",
        "We read 22.3% as applying to Rice & Oat together, not to each one.",
    ]
    assert all(note in l01["card"] for note in l01["notes"]) and "Warning" not in l01["card"]

    # a hint with nothing else open: the block says it, and no sentence repeats it
    assert "pectin (INS 440)" in hint_only["hint"]
    assert hint_only["reason"] is None
