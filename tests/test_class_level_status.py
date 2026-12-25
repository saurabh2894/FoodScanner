"""Browser display test: the class-level match status for recognised-by-name holds (display only)."""
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = r"""
const {chromium}=require('playwright');const http=require('http'),fs=require('fs');
const dist=process.argv[2];const cases=JSON.parse(process.argv[3]);
const srv=http.createServer((q,r)=>{r.end(fs.readFileSync(dist+'/index.html'))});
srv.listen(0,async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:900}});const out=[];
for(const c of cases){await p.goto('http://127.0.0.1:'+srv.address().port);await p.fill('#label-text',c);await p.click('#analyse');
out.push({h2:await p.locator('#result h2').innerText(),status:await p.locator('#result .class-level-status').count()?await p.locator('#result .class-level-status').innerText():null,reason:await p.locator('#result .classification-reason').count()?await p.locator('#result .classification-reason').innerText():null});}
await b.close();srv.close();console.log(JSON.stringify(out));});
"""
CASES = ["Tapioca flour", "Curry powder", "Rajgira flour", "Ingredients: desiccated coconut, ...", "wheat flour, water, salt, yeast", "Ingredients: Sugar, yeast", "Plain mineral water", "Ingredients: rice, salt."]


def test_class_level_status_only_on_recognised_by_name_holds():
    dist = ROOT / "web_preview" / "dist"
    if not (dist / "index.html").exists():
        pytest.skip("build web_preview first")
    f = ROOT / "tests" / "_cls_tmp.js"
    f.write_text(SCRIPT)
    try:
        r = subprocess.run(["node", str(f), str(dist), json.dumps(CASES)], capture_output=True, text=True, timeout=90)
    finally:
        f.unlink()
    assert r.returncode == 0, r.stderr[-400:]
    o = json.loads(r.stdout.strip().splitlines()[-1])
    for i in (0, 1):  # recognised by name, no group: class-level match with a visible reason
        assert o[i]["status"] == "Status: class-level match" and o[i]["h2"].startswith("Class-level match") and o[i]["reason"].startswith(("We know these names", "We know the ingredients", "We know this is a spice blend"))      # UPDATED (reason-plain-2): plain-words reason line, spice blend included
    for i in (2, 3, 4, 5):  # unknown word, cut-off list, flour hold, multi-item pattern miss: stay plain holds
        assert o[i]["status"] is None and o[i]["h2"] == "Not enough information to assign a NOVA group"
    assert o[6]["status"] is None and o[7]["status"] is None and o[7]["h2"].startswith("NOVA group")
