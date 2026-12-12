"""Tests for Task 3: Lexicon 1 - Sourced ingredient vocabulary."""
from pathlib import Path
import pytest

from foodscan.tables import load_table
from foodscan.classify import lookup
from foodscan.normalise import normalise_ingredient
from foodscan.pipeline import analyse_text

ROOT = Path(__file__).resolve().parent.parent

ADDED_TERMS = {
    # Package A (nuts and seeds)
    "almonds": "nut_seed",     # provenance-fixes-1: conditioned nut/seed kind (item-level salt/sugar condition)
    "pumpkin seeds": "nut_seed",     # provenance-fixes-1: conditioned nut/seed kind (item-level salt/sugar condition)
    "flax seeds": "nut_seed",     # provenance-fixes-1: conditioned nut/seed kind (item-level salt/sugar condition)
    # Package B (herbs and spices)
    "ajwain": "herb_spice",
    "bishop's seed": "herb_spice",
    "aniseed": "herb_spice",
    "caraway": "herb_spice",
    "bay leaf": "herb_spice",
    "capsicum powder": "herb_spice",
    "fennel": "herb_spice",
    "fennel seeds": "herb_spice",
    "fenugreek": "herb_spice",
    "nutmeg": "herb_spice",
    "mace": "herb_spice",
    "mint": "herb_spice",
    "mustard": "herb_spice",
    "pepper": "herb_spice",
    "long pepper": "herb_spice",
    "white pepper": "herb_spice",
    "black pepper bits": "herb_spice",
    "red chili": "herb_spice",
    "chillies": "herb_spice",
    "chilli flakes": "herb_spice",
    "schezwan pepper": "herb_spice",
    "dried curry leaves": "herb_spice",
    # Package D (dried fruit)
    "black raisin": "fruit",         # retyped whole_food -> fruit by class-bulk-3 (same behaviour plus the item-level sugar/syrup/salt guard; source unchanged)
}
# Package E (plain juices: apple, grape, orange, pineapple juice) is HELD, not added: see test_juice_rows_are_held below and evaluation/lexicon_1_flip_check/README.md.


def test_added_lexicon_rows_exist_with_kind_and_provisional_source():
    rows = {r["term"]: r for r in load_table("lexicon.csv")}
    for term, expected_kind in ADDED_TERMS.items():
        assert term in rows, f"missing lexicon row for {term}"
        row = rows[term]
        assert row["kind"] == expected_kind, f"wrong kind for {term}: {row['kind']} != {expected_kind}"
        src = row["source"].split("): ", 1)[1] if row["source"].startswith("RECOGNITION-ONLY (species-identity audit 24m") else row["source"]  # audit-24m demotion keeps the original source text
        assert src.startswith("PROVISIONAL: FAO 2019 (ca5644en.pdf) Table 1 Group 1 p.11"), f"invalid source for {term}: {row['source']}"
        assert "exact label term seen on" in row["source"], f"source for {term} missing evidence citation: {row['source']}"


def test_explicit_exclusions_and_blocked_items_did_not_get_rows():
    rows = {r["term"]: r for r in load_table("lexicon.csv")}

    # Pulps and purees
    for pulp in ["mango pulp", "papaya pulp", "pear pulp", "banana pulp", "tomato puree", "tomato paste", "raw mango pulp"]:
        assert pulp not in rows, f"pulp {pulp} should not be in lexicon.csv"

    # Juice concentrates
    for conc in ["apple juice concentrate", "lemon juice concentrate", "orange juice concentrate", "fruit juice concentrate"]:
        assert conc not in rows, f"concentrate {conc} should not be in lexicon.csv"

    # Starches
    # Historical pmc-decisions-1 lifted plain/tapioca starch only. Later direct-culinary-2
    # adds corn starch under the exact FAO corn-starch class and USDA NALT identity.
    # Potato and modified forms remain excluded; maize starch is an alias, not a row.
    for starch in ["modified starch", "maize starch"]:  # culinary-gaps-24: potato starch added as a row on the same FAO clause as tapioca/corn starch
        assert starch not in rows, f"starch {starch} should not be in lexicon.csv"
    assert rows['corn starch']['kind'] == 'culinary'
    assert 'starches extracted from corn and other plants' in rows['corn starch']['source']
    for starch in ["tapioca starch", "starch"]:
        assert starch not in rows or (rows[starch]["kind"] == "culinary" and "FAO 2019" in rows[starch]["source"]), f"{starch} may only be the owner-lifted culinary row"

    # Milk and derivative terms held for decision
    for milk in ["whey", "whey powder"]:
        # UPDATED (label-terms-g1): whey may exist ONLY as an unplaced-kind row (recognised by name, never placed)
        assert milk not in rows or rows[milk]["kind"] == "unplaced", f"milk/mineral term {milk} should not be in lexicon.csv"
    # UPDATED (owner decision 2026-12-07, label-terms-m8): the owner places added vitamins and minerals as
    # neutral like added water; the 2026-11-21 held-sources gate is superseded.
    for vit in ["vitamins & minerals", "vitamins and minerals"]:
        assert vit not in rows or rows[vit]["kind"] == "neutral", f"{vit} may only be a neutral row"

    # OCR / label typos
    for typo in ["tumeric", "com meal", "refined palmolien oil", "maltodectrin"]:
        assert typo not in rows, f"typo {typo} should not be in lexicon.csv"

    # Plain juices held (senior review): the bare term does not establish fresh/pasteurized versus reconstituted from concentrate
    for juice in ["apple juice", "grape juice", "orange juice", "pineapple juice"]:
        assert rows[juice]["kind"] == "fruit_juice"  # fruit-forms-23: recognition only; bare form still abstains

    # Condition-blocked candidate items
    assert "roasted peanuts" not in rows, "roasted peanuts on b1/N15 has added sugar/salt, must be blocked"
    # UPDATED (coverage-queue-1): the block is lifted for the plain form only. The FAO clause (quoted in the wheat flakes row) names plain corn flakes as minimally
    # processed; "plain single-grain flake only" is the row's own condition, and sugar, flavour or colour items on the label still decide the result (tests/test_coverage_queue_1.py).
    assert rows["corn flakes"]["kind"] == "whole_food" and "plain corn flakes" in rows["corn flakes"]["source"]
    assert "cranberry" not in rows, "cranberry on b1/N14 does not establish plain dried status, must be blocked"


def test_condition_handling_processed_forms_stay_unassessed():
    # Processed/sweetened forms of added terms must get NO row and remain unassessed
    processed_forms = [
        "apple juice concentrate",
        "salted roasted peanuts",
        "orange juice concentrate",
        "grape juice concentrate",
        "pineapple juice concentrate",
    ]
    rows = {r["term"]: r for r in load_table("lexicon.csv")}
    approved_markers = {"apple juice concentrate", "orange juice concentrate", "grape juice concentrate", "pineapple juice concentrate"}      # UPDATED (owner yes 2026-12-05 11:50 PM): orange, grape and pineapple joined the approved markers; lime, strawberry, white grape and modified tapioca starch too (test_owner_juice_starch_2026_12_05.py)      # marker-rows-1 (owner-approved, FAO section 3 'fruit juice concentrates', class-level): still NO lexicon row, but no longer unassessed
    for item in processed_forms:
        assert item not in rows, f"{item} should not have a lexicon row"
        r = analyse_text(f"Ingredients: {item}.", source="text")
        if item in approved_markers:
            assert r.answered and r.group == 4 and item not in r.unassessed, f"{item} is an approved strong marker"
        elif item == "salted roasted peanuts":
            # nalt-names-7: ground-nut identity plus FAO named roasting and salted-nut Group3 clauses.
            # Still no conditioned lexicon row and never Group1 merely because peanut is now recognised.
            assert r.answered and r.group == 3 and item not in r.unassessed
        else:
            assert item in r.unassessed, f"{item} should stay unassessed"


def test_normalise_ingredient_maps_new_terms_to_kind():
    # Test that normalise_ingredient together with lookup maps new terms to their kind
    for term, expected_kind in [("Almonds", "nut_seed"), ("Ajwain", "herb_spice"), ("Black Raisin", "fruit")]:      # class-bulk-3 retype (kind column only)
        norm = normalise_ingredient(term)
        assert norm.name == term.lower()
        info = lookup(norm.name)
        assert info is not None
        assert info["kind"] == expected_kind


def test_juice_rows_are_held():
    """FAO 2019 Table 1 Group 1 lists 'fresh or pasteurized fruit or vegetable juices (with no added sugar, sweeteners or flavours)'; pp. 9-10 list 'fruit juice concentrate'
    among the substances of ultra-processed foods. A bare 'apple juice' does not say which, and the unknown crosses the Group 1 / Group 4 boundary, so the four juice rows
    are held (same discipline as cranberry). They stay unassessed; nothing else changes."""
    for juice in ["apple juice", "grape juice", "orange juice", "pineapple juice"]:
        r = analyse_text(f"Ingredients: {juice}.", source="text")
        assert not r.answered and juice in r.unplaced, juice  # fruit-forms-23: separate conditioned recognition
