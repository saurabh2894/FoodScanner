"""reason-plain-3: the animal-or-dairy-food hold reads as plain English and keeps every name as the engine wrote it.

Display only. The engine reason is unchanged; only the sentence drawn on the card differs.
"""
import json
import subprocess
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

ROOT = Path(__file__).resolve().parents[1]
ONE = "Ingredients: Milk, spices"
SEVERAL = "Ingredients: Milk & Milk Solids."
NEIGHBOUR = "Ingredients: Coriander, Salt."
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


def plain(names):
    return ("We know every word, but this list has " + names + " beside other items, and nothing we have read says how "
            "that food was processed, so we cannot give a group.")


def test_engine_reason_is_unchanged():
    assert analyse_text(ONE, source="text").reason == (
        "recognised ingredients, but the list has an animal or dairy food (Milk) beside other items, and no source read "
        "says how that food was processed, so the group cannot be set")


def test_card_says_the_animal_food_hold_in_plain_english():
    dist = ROOT / "web_preview" / "dist"
    if not (dist / "index.html").exists():
        pytest.skip("build web_preview first")
    probe = subprocess.run(["node", "-e", "require('playwright')"], cwd=ROOT / "tests" / "js", capture_output=True)
    if probe.returncode:
        pytest.skip("needs playwright")
    f = ROOT / "tests" / "_review7_tmp.js"
    f.write_text(SCRIPT)
    try:
        r = subprocess.run(["node", str(f), str(dist), json.dumps([ONE, SEVERAL, NEIGHBOUR])], capture_output=True, text=True,
                           timeout=120)
    finally:
        f.unlink()
    assert r.returncode == 0, r.stderr[-600:]
    one, several, neighbour = json.loads(r.stdout.strip().splitlines()[-1])
    assert "Reason: recognised ingredients, but the list has an animal or dairy food" not in one
    assert one == plain("Milk")
    assert several == plain("Milk; Milk Solids")
    # the neighbouring "combination does not match" rule keeps its own sentence
    assert neighbour == "We know the ingredients, but this mix does not fit our rules for group 1, 2 or 3."
