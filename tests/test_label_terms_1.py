"""Label terms recognised BY NAME (batch g1): open-source identity only (Wikidata CC0), no group effect, never a placed head.
All cases SYNTHETIC. Each row cites its Wikidata item; none is placed."""
from __future__ import annotations

import csv
import re
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

ROOT = Path(__file__).resolve().parent.parent
ROWS = [r for r in csv.DictReader((ROOT / "src" / "foodscan" / "resources" / "lexicon.csv").open(encoding="utf-8-sig", newline="")) if "label-terms-g1" not in r["source"] and r["source"].count("Wikidata Q") == 1 and r["kind"] == "unplaced" and "label sample" in r["source"]]


def test_synthetic_the_batch_has_105_wikidata_rows_each_cites_wikidata_and_is_unplaced():
    # UPDATED (label-terms-i1): batch i1 adds 30 Wikidata rows with the same source shape, so the count is 135
    # UPDATED (unplaced-audit 2026-12-10): 'lime juice' is now a placed fruit_juice row (same basis as lemon juice and orange juice), so one row left this filter: 135 -> 134
    # UPDATED (corn-flour-1, owner instruction 2026-12-10): 'corn flour' is now a placed kind-flour row (FAO 2019 Table 1 Group 1 p.11, flour from corn), so one more row left this filter: 134 -> 133
    # UPDATED (fat-terms-1, owner instruction 2026-12-10): 'milk fat' is now a placed kind-culinary row (FAO 2019 Table 1 Group 2 p.11, class-instance), so one more row left this filter: 133 -> 132
    # UPDATED (vitamin-neutral-1, owner decision 2026-12-13 relayed by main): 'vitamin a' and 'vitamin d' are now NEUTRAL recognition rows
    # (the 2026-12-07 neutral rule for the collective 'vitamins' extended to the lettered vitamins), so two rows left this unplaced filter: 132 -> 130.
    # They keep their Wikidata identity and carry no group placement; pinned in tests/test_vitamin_neutral_1.py.
    assert len(ROWS) == 130
    for r in ROWS:
        assert r["source"].startswith("PROVISIONAL") and "UNPLACED (recognition only, no group effect)" in r["source"] and "abstention reason: no source places" in r["source"]
        assert re.search(r"Wikidata Q\d+ ", r["source"])


@pytest.mark.parametrize("term", ["citric acid", "riboflavin", "niacin", "sodium bicarbonate"])  # UPDATED (cosmetic-markers-5): "xanthan gum" left this list; it is a strong cosmetic_additive marker (research/02 class 2, gelling/thickening; inference) and answers Group 4
def test_synthetic_a_listed_term_alone_is_recognised_by_name_and_abstains(term):
    a = analyse_text(f"Ingredients: {term}.", source="text")
    assert a.group is None and term in " ".join(a.unplaced).lower() and not a.unassessed


def test_synthetic_a_strong_marker_still_decides_group_4():
    assert analyse_text("Ingredients: Rice, maltodextrin, citric acid.", source="text").group == 4
