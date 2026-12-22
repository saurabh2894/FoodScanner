"""vocab-gap-1: first-time-user review of the live app (two of three real lists came back "No group").
1. "Curd Culture" (the label wording for a dahi starter culture) is recognised through the existing curd -> dahi alias by one PROVISIONAL `culture` row
   (same basis as the yoghurt culture row). Milk plus that culture is Group 1 under the unchanged milk-plus-culture rule; anything else keeps its behaviour.
2. Cranberries stay OUT of the vocabulary: a lexicon-1 senior-review exclusion that still stands (test_batch_e1.py, test_demand_bulk_1.py); not changed here.
3. The browser said "Make sure the whole ingredient list is there" for a hold whose only cause is unrecognised words on a complete list. The browser now says it is a gap
   in the word list. Display only: the engine result, reason and completeness are unchanged."""
import csv
import json
import re
import subprocess
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = (ROOT / "web_preview" / "template.html").read_text(encoding="utf-8")


def _row(term):
    with open(ROOT / "src/foodscan/resources/lexicon.csv", encoding="utf-8", newline="") as f:
        return next((r for r in csv.DictReader(f) if r["term"] == term), None)


def test_dahi_culture_row_is_a_provisional_culture_with_its_basis():
    r = _row("dahi culture")
    assert r["kind"] == "culture" and r["source"].startswith("PROVISIONAL, exact term not in a source")
    assert "Q2098111" in r["source"] and "curd to dahi name alias" in r["source"] and "asserts no placement" in r["source"]


@pytest.mark.parametrize("text", ["Ingredients: Toned Milk, Curd Culture.", "Ingredients: Milk, Curd Culture", "Ingredients: Milk, Dahi Culture."])
def test_milk_plus_curd_culture_is_group_1(text):
    a = analyse_text(text, source="text")
    assert a.group == 1, (text, a.reason)


@pytest.mark.parametrize("text", ["Ingredients: Sugar, Curd Culture.", "Ingredients: Curd Culture.", "Ingredients: Milk, Sugar, Curd Culture."])
def test_curd_culture_beside_anything_else_keeps_its_behaviour(text):
    a = analyse_text(text, source="text")
    assert a.group in (None, 3, 4) and "vocabulary" not in (a.reason or ""), (text, a.group, a.reason)
    assert a.group != 1


def test_cranberries_stay_out_of_the_vocabulary():
    a = analyse_text("Ingredients: Oats, Cranberries, Sugar, Salt.", source="text")
    assert a.group is None and "not in the local vocabulary" in a.reason and "Cranberries" in a.reason
    assert _row("cranberries") is None and _row("cranberry") is None


def _helper():
    m = re.search(r"  function vocabGapOnly\(a\) \{.*?\n  \}\n", TEMPLATE, re.S)
    assert m, "vocabGapOnly missing from the template"
    return m.group(0)


def test_template_uses_the_helper_before_the_generic_hold_message():
    # UPDATED (review-ui-2, 2026-12-22): the generic hold line no longer blames the user. It used to read "Make sure the whole
    # ingredient list is there", which accuses a complete list of being incomplete; it now says what stopped it. The order this
    # test guards is unchanged: the vocabulary-gap sentence still comes first.
    assert TEMPLATE.index("if (vocabGapOnly(a))") < TEMPLATE.index("We cannot give a group for this list yet")
    # UPDATED (vocab-gap-msg, owner copy 2026-12-18): the sentence was shortened and now ends "This is a gap in our word list, not in your list."
    assert "This is a gap in our word list, not in your list." in TEMPLATE
    assert "Make sure the whole ingredient list is there" not in TEMPLATE


GAP = "Ingredients: Oats, Cranberries, Sugar, Salt."
CASES = [
    (GAP, True),                                                  # complete list, unknown word: a vocabulary gap
    ("Ingredients: Milk, Cranberries", True),                     # no full stop: the accounting note is only "last item not in the vocabulary"
    ("Ingredients: Sugar, refined wheat flo", False),             # looks cut off: the old advice stays
    ("Ingredients: Sugar, Cranberries (red", False),              # unclosed bracket: the old advice stays
    ("Ingredients: Sugar, Cranberries, ...", False),              # open-ended list
    ("Nutrition facts only: energy 450 kcal", False),             # no list
    ("Ingredients: Sugar, salt.", False),                         # answered (Group 3 or 4): never used
]


def test_vocab_gap_only_decides_on_the_hold_reason_and_the_accounting_reasons():
    payload = []
    for text, _ in CASES:
        a = analyse_text(text, source="text")
        payload.append({"answered": a.answered, "group": a.group, "retake": getattr(a, "retake", None), "reason": a.reason, "completeness": a.completeness})
    script = "const a=JSON.parse(process.argv[1]);" + _helper() + "console.log(JSON.stringify(a.map(vocabGapOnly)));"
    r = subprocess.run(["node", "-e", script, json.dumps(payload)], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-400:]
    assert json.loads(r.stdout.strip().splitlines()[-1]) == [expected for _, expected in CASES]


def test_browser_shows_the_gap_message_only_for_a_vocabulary_gap():
    dist = ROOT / "web_preview" / "dist"
    if not (dist / "index.html").exists():
        pytest.skip("build web_preview first")
    script = (r"const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
              r"await p.setContent(fs.readFileSync(process.argv[1]+'/index.html','utf8'));const out=[];for(const c of JSON.parse(process.argv[2])){"
              r"await p.fill('#label-text',c);await p.click('#analyse');out.push(await p.locator('#result .what-means').innerText());}"
              r"await b.close();console.log(JSON.stringify(out));})();")
    r = subprocess.run(["node", "-e", script, str(dist), json.dumps([GAP, "Ingredients: Sugar, refined wheat flo"])], capture_output=True, text=True, timeout=90, cwd=ROOT)
    assert r.returncode == 0, r.stderr[-400:]
    gap, cut = json.loads(r.stdout.strip().splitlines()[-1])
    assert "gap in our word list" in gap and "whole ingredient list" not in gap
    # UPDATED (review-ui-2, 2026-12-22): the generic hold line no longer blames the user for a complete list, so the cut-off case
    # now reads the neutral line. Both cases are pinned: the vocabulary-gap sentence still names the gap, the other says what stopped it.
    assert "We cannot give a group for this list yet" in cut and "Make sure the whole ingredient list is there" not in cut
