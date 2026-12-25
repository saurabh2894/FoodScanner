"""The herb-only hold is displayed in plain English without changing neighbouring holds."""
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HERBS = "Ingredients: Turmeric, chilli powder, coriander powder"
ANIMAL = "Ingredients: Milk, spices"
COMBINATION = "Ingredients: Sugar, salt."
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


def test_herb_hold_and_neighbouring_reasons():
    dist = ROOT / "web_preview" / "dist"
    if not (dist / "index.html").exists():
        pytest.skip("build web_preview first")
    probe = subprocess.run(["node", "-e", "require('playwright')"], cwd=ROOT / "tests" / "js", capture_output=True)
    if probe.returncode:
        pytest.skip("needs playwright")
    f = ROOT / "tests" / "_review8_tmp.js"
    f.write_text(SCRIPT)
    try:
        r = subprocess.run(["node", str(f), str(dist), json.dumps([HERBS, ANIMAL, COMBINATION])],
                           capture_output=True, text=True, timeout=120)
    finally:
        f.unlink()
    assert r.returncode == 0, r.stderr[-600:]
    herbs, animal, combination = json.loads(r.stdout.strip().splitlines()[-1])
    assert "Reason: recognised ingredients" not in herbs
    assert herbs == ("We know these are herbs or spices, but that does not show how the food was made, "
                     "so we cannot give a group.")
    assert animal == ("We know every word, but this list has Milk beside other items, and nothing we have read says "
                      "how that food was processed, so we cannot give a group.")
    assert combination == "We know the ingredients, but this mix does not fit our rules for group 1, 2 or 3."
