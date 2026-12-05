"""Batch label-terms-m3: 88 Open Food Facts rows (ODbL, exact English name), all kind unplaced. SYNTHETIC cases."""
from __future__ import annotations

import csv
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

RES = Path(__file__).resolve().parents[1] / "src" / "foodscan" / "resources"
OFF = ['almond flour', 'almond milk', 'aloe vera', 'barley malt vinegar', 'bee honey', 'beta-galactosidase', 'bifidobacterium bifidum', 'bifidobacterium lactis', 'bifidobacterium longum', 'black carrot', 'black lentil flour', 'black lentils', 'burdock', 'button mushroom', 'californian almonds', 'candied orange peel', 'candy sugar', 'caseinate', 'citrus fibre', 'clove oil', 'cocoa butter substitute', 'coconut flakes', 'coconut flour', 'coconut water', 'defatted peanut flour', 'dried fenugreek leaf', 'eucalyptus oil', 'fresh cream', 'fruit vinegar', 'ginseng', 'grape must', 'heavy cream', 'hemicellulase', 'hops', 'hydrolyzed collagen', 'lacticaseibacillus paracasei', 'lentil flour', 'light tuna', 'liquid egg', 'liquid smoke', 'malted wheat flakes', 'malted wheat flour', 'maltitol syrup', 'maltose', 'maltose syrup', 'mint oil', 'modified wheat starch', 'natural caffeine', 'non-hydrogenated palm oil', 'oat fibre', 'oatmeal', 'olive', 'organic hops', 'palm and palm kernel oil', 'palm fat', 'palm sugar', 'paneer', 'poppyseed', 'pork fat', 'pork skin', 'purple sweet potato', 'quinoa seeds', 'rapeseed', 'rice crispies', 'rice vinegar', 'rice wine', 'rusk', 'sage oil', 'siberian ginseng', 'sourdough powder', 'spinach leaves', 'sugarcane', 'sundried tomatoes', 'tapioca dextrin', 'tea leaf', 'tempeh', 'thyme oil', 'vegetable margarine', 'vermicelli', 'walnut kernel', 'wheat sourdough', 'wheat sourdough powder', 'whey permeate powder', 'whole wheat kernels', 'xylose', 'yeast protein', 'yogurt', 'yogurt powder']


@pytest.mark.parametrize("term", OFF)
def test_synthetic_a_listed_term_is_recognised_by_name_and_abstains(term):
    a = analyse_text(f"Ingredients: rice, {term}.", source="text")
    assert a.group is None and term in " ".join(a.unplaced).lower() and not a.unassessed


def test_every_m3_row_is_unplaced_and_names_its_open_source():
    odbl = {r["term"]: r for r in csv.DictReader((RES / "lexicon_odbl.csv").open(encoding="utf-8", newline=""))}
    assert all(odbl[t]["kind"] == "unplaced" and "ODbL 1.0" in odbl[t]["source"] for t in OFF)
    assert len(odbl) == 215  # UPDATED (owner yes 10:46 PM, m4 adds 15 rows)
