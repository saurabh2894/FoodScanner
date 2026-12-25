"""reason-plain-2: the spice-blend hold reads in plain English like the other reason lines.

Display only. The engine reason is unchanged; only the sentence drawn on the card differs.
"""
import json
import subprocess
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = r"""
const {chromium}=require('playwright');const http=require('http'),fs=require('fs');
const dist=process.argv[2],lists=JSON.parse(process.argv[3]);
const srv=http.createServer((q,r)=>{r.end(fs.readFileSync(dist+'/index.html'))});
srv.listen(0,async()=>{const b=await chromium.launch();const out=[];
const p=await b.newPage({viewport:{width:390,height:844}});
await p.goto('http://127.0.0.1:'+srv.address().port);
for(const t of lists){await p.fill('#label-text',t);await p.click('#analyse');await p.waitForTimeout(500);
out.push(await p.locator('#result .classification-reason').innerText());}
await b.close();srv.close();console.log(JSON.stringify(out));});
"""


def test_engine_reason_is_unchanged():
    assert analyse_text("Curry powder", source="text").reason == (
        "recognised by name only: Curry powder is a spice blend. No source read gives its recipe, so the group cannot be set from the name alone")


def card_reason(text):
    dist = ROOT / "web_preview" / "dist"
    if not (dist / "index.html").exists():
        pytest.skip("build web_preview first")
    probe = subprocess.run(["node", "-e", "require('playwright')"], cwd=ROOT / "tests" / "js", capture_output=True)
    if probe.returncode:
        pytest.skip("needs playwright")
    f = ROOT / "tests" / "_reason_blend_tmp.js"
    f.write_text(SCRIPT)
    try:
        r = subprocess.run(["node", str(f), str(dist), json.dumps([text])], capture_output=True, text=True, timeout=120)
    finally:
        f.unlink()
    assert r.returncode == 0, r.stderr[-600:]
    [reason] = json.loads(r.stdout.strip().splitlines()[-1])
    return reason


def test_card_shows_the_spice_blend_reason_in_plain_english():
    reason = card_reason("Curry powder")
    assert "Reason: recognised by name only:" not in reason
    assert reason == "We know this is a spice blend, but nothing we have read gives its recipe, so we cannot give a group: Curry powder."


def test_card_shows_the_plural_spice_blend_reason_in_plain_english():
    text = "Curry powder, Curry Powder"  # one row carries the spice-blend note, so naming it twice is what reaches the plural form
    assert analyse_text(text, source="text").reason.startswith("recognised by name only: Curry powder and Curry Powder are spice blends.")
    reason = card_reason(text)
    assert "Reason: recognised by name only:" not in reason
    assert reason == "We know these are spice blends, but nothing we have read gives their recipes, so we cannot give a group: Curry powder and Curry Powder."
