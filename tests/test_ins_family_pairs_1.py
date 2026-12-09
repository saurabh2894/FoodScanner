import csv
from dataclasses import asdict
import json
from pathlib import Path
import shutil
import subprocess

import pytest

from foodscan import pipeline
from foodscan.tables import load_table
from scripts.web_tables import tables


ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://www.fao.org/fileadmin/user_upload/jecfa_additives/docs/monograph4/additive-353-m4.pdf"
CASES = [("407", "407a", False), ("407a", "407", False), ("407", "410", True)]


def test_family_pair_data():
    with (ROOT / "src/foodscan/resources/ins_family_pairs.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert rows == [["code_a", "code_b", "source_url"], ["407", "407a", SOURCE]]
    assert load_table("ins_family_pairs.csv") == (dict(zip(rows[0], rows[1])),)


@pytest.mark.parametrize("tied,read,expect_hint", CASES)
def test_python_family_pair_only_changes_hint(monkeypatch, tied, read, expect_hint):
    monkeypatch.setattr(pipeline, "_ins_reference", lambda: {tied: {"name": "Carrageenan", "source": SOURCE}})
    text = f"Ingredients: Rice, Carrageenan (INS {read}), salt."
    with_pair = asdict(pipeline.analyse_text(text, source="text"))
    original_load = pipeline.load_table
    with monkeypatch.context() as m:
        m.setattr(pipeline, "load_table", lambda name: () if name == "ins_family_pairs.csv" else original_load(name))
        without_pair = asdict(pipeline.analyse_text(text, source="text"))

    hints = [w for w in with_pair["warnings"] if "Possible misread" in w]
    original_hints = [w for w in without_pair["warnings"] if "Possible misread" in w]
    assert len(original_hints) == 1
    assert len(hints) == int(expect_hint)
    if expect_hint:
        assert hints == original_hints
    else:
        without_pair["warnings"].remove(original_hints[0])
    assert with_pair == without_pair


@pytest.mark.skipif(shutil.which("node") is None, reason="node is required for browser engine")
def test_browser_family_pair_only_changes_hint():
    script = r"""
const fs = require("fs");
const {createEngine} = require(process.argv[1]);
const data = JSON.parse(fs.readFileSync(0, "utf8"));
const results = data.cases.map(([tied, read]) => {
  const t = {...data.tables, ins_names: [{ins: tied, name: "Carrageenan", source: data.source}]};
  const text = `Ingredients: Rice, Carrageenan (INS ${read}), salt.`;
  const withPair = createEngine(t).analyseText(text, {source: "text"});
  const withoutPair = createEngine({...t, ins_family_pairs: []}).analyseText(text, {source: "text"});
  return [withPair, withoutPair];
});
console.log(JSON.stringify(results));
"""
    proc = subprocess.run(
        ["node", "-e", script, str(ROOT / "web_preview/foodscan.js")],
        input=json.dumps({"tables": tables(), "cases": CASES, "source": SOURCE}),
        text=True, capture_output=True, check=True,
    )
    for (with_pair, without_pair), (_, _, expect_hint) in zip(json.loads(proc.stdout), CASES, strict=True):
        hints = [w for w in with_pair["warnings"] if "Possible misread" in w]
        original_hints = [w for w in without_pair["warnings"] if "Possible misread" in w]
        assert len(original_hints) == 1
        assert len(hints) == int(expect_hint)
        if expect_hint:
            assert hints == original_hints
        else:
            without_pair["warnings"].remove(original_hints[0])
        assert with_pair == without_pair
