"""Batch label-terms-j1: Open Food Facts taxonomy rows in lexicon_odbl.csv (ODbL), all kind unplaced. SYNTHETIC cases."""
from __future__ import annotations

import csv
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text
from foodscan.tables import load_table

RES = Path(__file__).resolve().parents[1] / "src" / "foodscan" / "resources"


# UPDATED (label-terms-m7, owner-approved placement batch 2026-12-07): "palmolein oil" left this list; it is now an alias of the placed palmolein row (Group 2 oils).
# UPDATED (owner decision 2026-12-07, label-terms-m8): milk solids is a Group 1 whole-food row now, so it
# leaves this list.
# UPDATED (recognition-gaps-3): "mixed spices" left this list; it is now a naming form of the placed row "spices" (synonyms.csv) and follows it (see tests/test_recognition_gaps_3.py).
@pytest.mark.parametrize("term", ["malted barley flour", "sooji", "creatine monohydrate"])
def test_synthetic_a_listed_term_is_recognised_by_name_and_abstains(term):
    a = analyse_text(f"Ingredients: rice, {term}.", source="text")
    assert a.group is None and term in " ".join(a.unplaced).lower() and not a.unassessed


def test_the_odbl_file_is_separate_and_every_row_names_its_source_and_the_licence():
    rows = list(csv.DictReader((RES / "lexicon_odbl.csv").open(encoding="utf-8", newline="")))
    # UPDATED (pink-salt-provenance, follow-up): three himalayan-salt family rows are same-kind (culinary) naming records here, because this file is read after
    # lexicon.csv and an unplaced row would override the placed row there. The MIT lexicon.csv carries no OFF text; everything else here stays unplaced.
    family = {"himalayan pink salt", "himalayan salt", "pink himalayan salt"}
    assert len(rows) >= 82 and all(r["kind"] == "unplaced" for r in rows if r["term"] not in family)
    assert all(r["kind"] == "culinary" for r in rows if r["term"] in family)
    assert all("ODbL 1.0" in r["source"] and "Open Food Facts" in r["source"] for r in rows)
    main = {r["term"] for r in csv.DictReader((RES / "lexicon.csv").open(encoding="utf-8", newline=""))}
    assert not main & {r["term"] for r in rows if r["term"] not in family}   # UPDATED (pink-salt-provenance): the family terms appear in both files by design
    assert {r["term"] for r in rows} <= {r["term"] for r in load_table("lexicon.csv")}


def test_notice_and_readme_carry_the_odbl_attribution():
    root = RES.parents[2]
    n = (root / "NOTICE").read_text(encoding="utf-8")
    assert "Open Food Facts ingredients taxonomy (ODbL 1.0" in n and "lexicon_odbl.csv" in n
    assert "ODbL" in (root / "README.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("text", ["peanut butter", "corn flakes", "quinoa flakes"])
# UPDATED (owner yes 10:46 PM, groups B and C): cow's milk, coconut milk, chili powder, rennet, soy protein and carom seeds left this list. They are recognition-only now (see test_owner_bc_2026_12_05.py).
def test_synthetic_terms_left_out_of_j1_stay_unlisted(text):
    # left out: naming them changed pinned compound phrases or pinned probes of unrecognised terms
    odbl = {r["term"] for r in load_table("lexicon.csv") if "ODbL" in r["source"]}
    assert text not in odbl


def test_synthetic_html_entities_are_decoded_before_parsing():
    # label-terms-k1: a bulk export left "&quot;" in the text; its ";" split an item and left "&quot" as a fake ingredient
    a = analyse_text("Ingredients: Rice, vitamins &quot;A&quot;, salt, milk &amp; cream.", source="text")
    assert all("&quot" not in i and "&amp" not in i for i in a.ingredients) and "milk & cream" in a.ingredients


# UPDATED (group2-glucose-salt): "himalayan pink salt" is now a placed culinary row (Group 2, class-instance of salt); probe moved to the still-unplaced sibling "himalayan salt".
# UPDATED (pink-salt-provenance): the whole himalayan-salt family is placed now; the probe moves to the still-unplaced OFF row "sugar syrup".
@pytest.mark.parametrize("term", ["sugar syrup", "amchur", "enriched wheat flour"])
def test_synthetic_k1_probe_terms_are_recognised_by_name_and_abstain(term):
    a = analyse_text(f"Ingredients: rice, {term}.", source="text")
    assert a.group is None and term in " ".join(a.unplaced).lower() and not a.unassessed
