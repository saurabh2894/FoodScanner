"""Batch label-terms-h1: 39 Wikidata rows (counted in test_label_terms_1) and 9 NALT rows, all kind unplaced. SYNTHETIC cases."""
from __future__ import annotations

import csv
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

ROOT = Path(__file__).resolve().parent.parent
NALT = [r for r in csv.DictReader((ROOT / "src" / "foodscan" / "resources" / "lexicon.csv").open(encoding="utf-8-sig", newline="")) if "NALT, CC BY 4.0) concept" in r["source"] and r["kind"] == "unplaced" and "label sample" in r["source"]]


def test_synthetic_nine_nalt_rows_each_cites_its_concept_page_and_is_unplaced():
    # UPDATED (label-terms-i1): batch i1 adds one NALT row (iron) with the same source shape, so the count is 10
    # UPDATED (label-terms-m7, owner-approved placement batch 2026-12-07): potato flakes left this set (now a conditioned flour-kind row), so the count is 9
    assert len(NALT) == 9
    for r in NALT:
        assert r["source"].startswith("PROVISIONAL") and "UNPLACED (recognition only, no group effect)" in r["source"] and "abstention reason: no source places" in r["source"]
        assert "https://lod.nal.usda.gov/nalt/en/page/" in r["source"]


@pytest.mark.parametrize("term", ["cocoa solids", "enzymes", "vitamin d3", "egg whites"])  # UPDATED (cosmetic-markers-5): "titanium dioxide" left this list; it is a strong cosmetic_additive marker (research/02 class 2, colourings; inference) and answers Group 4
def test_synthetic_a_listed_term_is_recognised_by_name_and_abstains(term):
    a = analyse_text(f"Ingredients: rice, {term}.", source="text")
    assert a.group is None and term in " ".join(a.unplaced).lower() and not a.unassessed
