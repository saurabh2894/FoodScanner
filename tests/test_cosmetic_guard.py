"""Cosmetic / personal-care routing guard (cosmetic.py). Synthetic texts, not real-label validation.

Why the rule leans towards food: a false positive is worse than a missed cosmetic in a food app. A rose or kewra syrup that lists water,
sugar, rose and fragrance must not be told it is not a food label. So water (or aqua) never counts towards the guard, and a label that
starts with water needs a decisive marker. The accepted cost is that some water-first cosmetics go through the food path (MISSED below).
"""
import csv
import re
from pathlib import Path

import pytest

from foodscan.cli import format_analysis
from foodscan.cosmetic import MESSAGE, cosmetic_markers
from foodscan.evaluate import evaluate, format_report
from foodscan.pipeline import NOT_ENOUGH, analyse_image, analyse_text
from foodscan.tables import load_table

SHAMPOO = "Ingredients: Aqua, Sodium Laureth Sulfate, Cocamidopropyl Betaine, Parfum, Methylparaben."
COSMETIC = [
    SHAMPOO,
    "Ingredients: Glycerin, Parfum 0.5%, Sodium Lauryl Sulphate.",       # two supporting, no water first
    "Ingredients: Glycerin, Fragrance, Propyl Paraben.",                 # one supporting, one shared
    "INGREDIENTS Water/Aqua, Glycerin, Phenoxyethanol.",                 # water first, but a decisive marker
    "Ingredients: Water, Glycerin, Phenoxyethanol.",
    "Sodium palmate, glycerin. For external use only.",
]
# water first and no decisive marker: deliberately left to the food path
MISSED = [
    "Ingredients: Water (Aqua), Glycerin, Parfum 0.5%.",
    "INGREDIENTS Water/Aqua, Glycerin, Fragrance.",
    "Ingredients: Aqua, Glycerin, Propylparaben.",
    "Ingredients: Purified Water, Sodium Lauryl Sulphate, Methyl Paraben.",
]
FOOD = [
    "Ingredients: Water, Sugar, Rose, Fragrance.",                                # rose syrup
    "Ingredients: Water, Sugar, Kewra, Fragrance, Preservative (Sodium methyl paraben).",
    "Ingredients: Rose Water, Fragrance, Dimethicone.",
    "Ingredients: Carbonated Water, Fragrance, Dimethicone.",
    "Water, Sugar, Fragrance. Dermatologically tested.",                          # even two supporting markers
    "Ingredients: Water, Sugar, Preservative (Sodium methyl paraben).",          # water first and a paraben are food too
    "Ingredients: Water, Methylparaben, Propylparaben.",                          # shared markers never add up
    "Ingredients: Water, Vegetable oil, Antifoaming agent (Dimethicone).",
    "Ingredients: Sugar, Rose Water, Fragrance.",                                 # one supporting marker alone
    "Ingredients: Carbonated Water, Sugar, Fragrance.",                           # not plain water first
    "Ingredients: Egg white powder, Sodium lauryl sulphate.",
    "Ingredients: Sugar, Wheat flour, Salt. Fragrance of real saffron.",
    "Ingredients: Water, Sugar. Phenoxyethanol free.",
]


@pytest.mark.parametrize("source", ["text", "ocr"])
@pytest.mark.parametrize("text", COSMETIC)
def test_cosmetic_label_is_named_and_gets_no_group_and_no_score(text, source):
    a = analyse_text(text, source=source)
    assert a.product_type == "cosmetic" and a.cosmetic_markers
    assert not a.answered and a.group is None
    assert a.headline == MESSAGE and NOT_ENOUGH not in a.headline
    assert a.ingredients == [] and a.drivers == [] and a.unassessed == []
    assert a.completeness["assessed"] == {"items": 0, "not_assessed": 0}
    out = format_analysis(a)
    assert MESSAGE in out and NOT_ENOUGH not in out and "%" not in out.split("Recognised from")[0]


@pytest.mark.parametrize("text", FOOD + MISSED)
def test_food_label_with_a_cosmetic_sounding_word_is_not_caught(text):
    a = analyse_text(text, source="text")
    assert cosmetic_markers(text) == [] and a.product_type == "food" and a.headline != MESSAGE


class _Photo:
    def __init__(self, first, second):
        self.first, self.second = first, second

    def extract_text(self, path):
        return self.first

    def extract_text_alt(self, path):
        return self.second


@pytest.mark.parametrize("first,second", [(SHAMPOO, "unreadable"), ("~~ unreadable text 123 ~~", SHAMPOO)])
def test_photo_path_routes_on_either_reading_without_retake_advice(first, second):
    a = analyse_image("x.jpg", _Photo(first, second))
    assert a.product_type == "cosmetic" and a.retake is None


def test_coverage_excludes_cosmetic_rows(tmp_path):
    files = {"food.txt": "Ingredients: Refined wheat flour, sugar, emulsifier (INS 471), salt.",
             "held.txt": "Ingredients: Zzqq blorp.", "shampoo.txt": SHAMPOO}
    for name, text in files.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    labels = tmp_path / "labels.csv"
    with labels.open("w", newline="") as fh:
        csv.writer(fh).writerows([["file", "nova_ref", "status", "notes"], ["food.txt", "4", "confirmed", ""],
                                  ["held.txt", "", "uncertain", ""], ["shampoo.txt", "", "uncertain", ""]])
    rep = evaluate(labels)
    assert rep.total == 2 and rep.coverage == 0.5 and rep.accuracy == 1.0
    assert [o.row.file for o in rep.cosmetic] == ["shampoo.txt"]
    assert [o.row.file for o in rep.abstained] == ["held.txt"]
    text = format_report(rep)
    assert "Coverage:  1/2 answered" in text and "excluded from coverage (1)" in text


def test_every_marker_row_has_a_read_source_and_a_known_tier():
    for row in load_table("cosmetic_markers.csv"):
        assert "https://pmc.ncbi.nlm.nih.gov/articles/PMC" in row["source"], row["term"]
        assert row["tier"] in {"decisive", "supporting", "shared", "gate"} and row["where"] in {"first", "item", "anywhere"}
        assert re.search(r"\(read \d{4}-\d{2}-\d{2}, CC BY( 4\.0)?\)", row["source"]), row["term"]      # openly licensed only: no NC, no ND
        assert "NOVA rule" in row["source"]


def test_water_and_aqua_are_a_gate_and_never_a_marker():
    assert {r["term"]: r["tier"] for r in load_table("cosmetic_markers.csv") if r["term"] in ("water", "aqua")} == {"water": "gate", "aqua": "gate"}
    assert cosmetic_markers("Ingredients: Aqua, Sodium Laureth Sulfate.") == ["sodium laureth sulfate"]


def test_markers_stay_out_of_the_nova_tables():
    root = Path(__file__).resolve().parents[1]
    assert "cosmetic_markers" not in (root / "src/foodscan/classify.py").read_text(encoding="utf-8")
