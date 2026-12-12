"""Batch label-terms-m3: 88 Open Food Facts rows (ODbL, exact English name), all kind unplaced. SYNTHETIC cases."""
from __future__ import annotations

import csv
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

FAMILY = {"himalayan pink salt", "himalayan salt", "pink himalayan salt"}   # UPDATED (pink-salt-provenance): placed rows in lexicon.csv, no longer ODbL rows
RES = Path(__file__).resolve().parents[1] / "src" / "foodscan" / "resources"
OFF = ['almond flour', 'almond milk', 'aloe vera', 'barley malt vinegar', 'bee honey', 'beta-galactosidase', 'bifidobacterium bifidum', 'bifidobacterium lactis', 'bifidobacterium longum', 'black carrot', 'black lentil flour', 'black lentils', 'burdock', 'button mushroom', 'californian almonds', 'candied orange peel', 'candy sugar', 'caseinate', 'citrus fibre', 'clove oil', 'cocoa butter substitute', 'coconut flakes', 'coconut flour', 'coconut water', 'defatted peanut flour', 'dried fenugreek leaf', 'eucalyptus oil', 'fresh cream', 'fruit vinegar', 'ginseng', 'grape must', 'heavy cream', 'hemicellulase', 'hops', 'hydrolyzed collagen', 'lacticaseibacillus paracasei', 'lentil flour', 'light tuna', 'liquid egg', 'liquid smoke', 'malted wheat flakes', 'malted wheat flour', 'maltitol syrup', 'maltose', 'maltose syrup', 'mint oil', 'modified wheat starch', 'natural caffeine', 'non-hydrogenated palm oil', 'oat fibre', 'oatmeal', 'olive', 'organic hops', 'palm and palm kernel oil', 'palm fat', 'palm sugar', 'paneer', 'poppyseed', 'pork fat', 'pork skin', 'purple sweet potato', 'quinoa seeds', 'rapeseed', 'rice crispies', 'rice vinegar', 'rice wine', 'rusk', 'sage oil', 'siberian ginseng', 'sourdough powder', 'spinach leaves', 'sugarcane', 'sundried tomatoes', 'tapioca dextrin', 'tea leaf', 'tempeh', 'thyme oil', 'vegetable margarine', 'vermicelli', 'walnut kernel', 'wheat sourdough', 'wheat sourdough powder', 'whey permeate powder', 'whole wheat kernels', 'xylose', 'yeast protein', 'yogurt', 'yogurt powder']


@pytest.mark.parametrize("term", OFF)
def test_synthetic_a_listed_term_is_recognised_by_name_and_abstains(term):
    a = analyse_text(f"Ingredients: rice, {term}.", source="text")
    if term == "maltitol syrup":
        # UPDATED (cosmetic-markers-5): the new strong cosmetic_additive marker "maltitol" (research/02 class 2, non-sugar sweeteners; inference) matches inside this name and decides Group 4 before the
        # unplaced abstention is reached. The OFF row stays recognition-only; the marker answers the label.
        assert a.group == 4
        return
    if term == "modified wheat starch":
        # UPDATED (pin repair 2026-12-07): the m6 modified-starch marker decides Group 4 before the unplaced
        # abstention is reached; this had been silently failing since m6 (the file sits outside the quarter
        # lists). The OFF row stays recognition-only; the marker, not the row, answers the label.
        assert a.group == 4
        return
    assert a.group is None and term in " ".join(a.unplaced).lower() and not a.unassessed


def test_every_m3_row_is_unplaced_and_names_its_open_source():
    odbl = {r["term"]: r for r in csv.DictReader((RES / "lexicon_odbl.csv").open(encoding="utf-8", newline=""))}
    # UPDATED (group2-glucose-salt): the 'himalayan pink salt' ODbL row is removed (now a placed culinary row in lexicon.csv), so it leaves this list and the file holds 212 rows.
    # UPDATED (pink-salt-provenance): 'himalayan salt' and 'pink himalayan salt' moved the same way, so the file held 210 rows.
    # UPDATED (pink-salt-provenance, follow-up): the OFF naming records of the three family terms are back in this file as same-kind (culinary) rows so the MIT lexicon.csv carries no OFF text; 213 rows.
    assert all(odbl[t]["kind"] == "unplaced" and "ODbL 1.0" in odbl[t]["source"] for t in OFF if t not in FAMILY)
    # UPDATED (owner decision 2026-12-07, label-terms-m8): the 'milk solids' row moved into lexicon.csv as a
    # PROVISIONAL Group 1 whole-food row, so the ODbL file holds 214 rows.
    # UPDATED (owner decision 2026-12-09, fruit-pulp rule): the 'tomato pulp' ODbL row is removed, because the general
    # "<fruit or vegetable> pulp" rule now recognises it and answers Group 1 through the tomato vegetable row. 213 rows.
    # UPDATED (coverage-queue-1): one OFF-derived row added ('wheat fibre', British spelling of the OFF entry 'wheat fiber'; unplaced, identity only). 214 rows.
    assert len(odbl) == 214
