"""reason-plain-1: the reason line a shopper reads is plain English and names every word we do not know.

Display only. The engine reason is unchanged (the page still keys on it); only the sentence drawn on the card differs.
"""
import json
import subprocess
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

ROOT = Path(__file__).resolve().parents[1]
GAP = "Ingredients: Oats, Xyzzy Flakes, sugar, salt, Qwop Gum."
MIXED = "Ingredients: Oats, Xyzzy, Banana Powder."
SCRIPT = r"""
const {chromium}=require('playwright');const http=require('http'),fs=require('fs');
const dist=process.argv[2],lists=JSON.parse(process.argv[3]);
const srv=http.createServer((q,r)=>{r.end(fs.readFileSync(dist+'/index.html'))});
srv.listen(0,async()=>{const b=await chromium.launch();const out=[];
const p=await b.newPage({viewport:{width:390,height:844}});
await p.goto('http://127.0.0.1:'+srv.address().port);
for(const t of lists){await p.fill('#label-text',t);await p.click('#analyse');await p.waitForTimeout(500);
out.push({reason:await p.locator('#result .classification-reason').innerText(),means:await p.locator('#result .what-means').innerText()});}
await b.close();srv.close();console.log(JSON.stringify(out));});
"""


def test_engine_reason_is_unchanged():
    assert analyse_text(GAP, source="text").reason == (
        "ingredients not in the local vocabulary, so processing level cannot be judged: Xyzzy Flakes, Qwop Gum")


def test_card_names_the_unknown_words_in_plain_english():
    dist = ROOT / "web_preview" / "dist"
    if not (dist / "index.html").exists():
        pytest.skip("build web_preview first")
    probe = subprocess.run(["node", "-e", "require('playwright')"], cwd=ROOT / "tests" / "js", capture_output=True)
    if probe.returncode:
        pytest.skip("needs playwright")
    f = ROOT / "tests" / "_review6_tmp.js"
    f.write_text(SCRIPT)
    try:
        r = subprocess.run(["node", str(f), str(dist), json.dumps([GAP, MIXED])], capture_output=True, text=True, timeout=120)
    finally:
        f.unlink()
    assert r.returncode == 0, r.stderr[-600:]
    gap, mixed = json.loads(r.stdout.strip().splitlines()[-1])
    assert gap["reason"] == "We do not know these words yet: Xyzzy Flakes, Qwop Gum."
    # the vocabulary-gap display logic still fires: it reads a.reason, not the drawn sentence
    assert "gap in our word list" in gap["means"]
    # a second open point is kept, also in plain words
    assert mixed["reason"] == ("We do not know these words yet: Xyzzy. We do not know what is in this powder: Banana Powder.")
