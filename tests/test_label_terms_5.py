"""Batch label-terms-m1: 61 Wikidata rows (CC0) and 23 Open Food Facts rows (ODbL), all kind unplaced. SYNTHETIC cases."""
from __future__ import annotations

import csv
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

RES = Path(__file__).resolve().parents[1] / "src" / "foodscan" / "resources"
# UPDATED (label-terms-m7, owner-approved placement batch 2026-12-07): 'big cardamom' left this list; it is now a placed herb_spice row (FAO Group 1 herbs-and-spices clause, class-instance).
WD = ['beta carotene', 'bht', 'blueberry fruit', 'bread improver', 'broken wheat', 'bromelain', 'butylated hydroxytoluene', 'calcium', 'carbon dioxide', 'choline', 'choline bitartrate', 'choline chloride', 'chromium picolinate', 'coconut powder', 'cucumber seed', 'custard powder', 'date syrup', 'dry coconut', 'ergocalciferol', 'ethyl alcohol', 'ferrous fumarate', 'flattened rice', 'flour improver', 'inositol', 'isomalt', 'jalapeno', 'khoya', 'lauric acid', 'lecithin', 'magnesium carbonate', 'magnesium glycinate', 'magnesium oxide', 'mixed fruit jam', 'monk fruit', 'myristic acid', 'nata de coco', 'nicotinamide', 'papain', 'phospholipids', 'popped corn', 'potassium iodate', 'potassium nitrate', 'sabudana', 'sago flour', 'silver leaf', 'sodium acetate', 'sodium metabisulfite', 'star aniseed', 'stevia', 'steviol glycoside', 'tamarind concentrate', 'tetrasodium pyrophosphate', 'tocopherol', 'tocopherols', 'tribasic calcium phosphate', 'trisodium citrate', 'turmeric extract', 'white flour', 'xylitol', 'zinc']
OFF = ['arabica coffee', 'barley flakes', 'cane jaggery', 'cardamom seeds', 'cashewnut', 'cheddar cheese', 'cracked black pepper', 'demineralised whey', 'green chili', 'hydrolyzed pea protein', 'instant coffee', 'isolated wheat protein', 'kashmiri chilli powder', 'kombucha culture', 'pea flour', 'pink himalayan salt', 'rhizopus', 'rice crisps', 'rose water', 'salmon fish oil', 'spirulina extract', 'vanilla pod', 'wheat malt']


# UPDATED (unplaced-audit 2026-12-10): three rows of this batch are now placed lexicon rows (FAO Group 1 grits/flakes and herbs-and-spices clauses, class-instance, PROVISIONAL)
# and 'steviol glycoside' is now a strong marker row (singular of the existing steviol glycosides row). The cases stay in the list; their expectation moved.
AUDIT_PLACED = {"broken wheat", "flattened rice", "star aniseed"}
AUDIT_MARKER = {"steviol glycoside"}
# UPDATED (pink-salt-provenance): the himalayan-salt family moved from lexicon_odbl.csv to placed culinary rows in lexicon.csv (Group 2, class-instance of salt).
SALT_FAMILY = {"himalayan salt", "pink himalayan salt"}


@pytest.mark.parametrize("term", WD + OFF)
def test_synthetic_a_listed_term_is_recognised_by_name_and_abstains(term):
    a = analyse_text(f"Ingredients: rice, {term}.", source="text")
    if term in SALT_FAMILY:
        assert a.group == 3 and term not in " ".join(a.unplaced).lower() and not a.unassessed
    elif term in AUDIT_PLACED:
        assert term not in " ".join(a.unplaced).lower() and not a.unassessed
    elif term in AUDIT_MARKER:
        assert a.group == 4 and not a.unassessed
    else:
        assert a.group is None and term in " ".join(a.unplaced).lower() and not a.unassessed


def test_every_m1_row_is_unplaced_and_names_its_open_source():
    main = {r["term"]: r for r in csv.DictReader((RES / "lexicon.csv").open(encoding="utf-8", newline=""))}
    odbl = {r["term"]: r for r in csv.DictReader((RES / "lexicon_odbl.csv").open(encoding="utf-8", newline=""))}
    # UPDATED (unplaced-audit 2026-12-10): the three placed rows keep their Wikidata identity citation but are no longer kind unplaced
    assert all((main[t]["kind"] == "unplaced" or t in AUDIT_PLACED) and "Wikidata" in main[t]["source"] and "CC0" in main[t]["source"] for t in WD)
    assert all(odbl[t]["kind"] == "unplaced" and "ODbL 1.0" in odbl[t]["source"] for t in OFF if t not in SALT_FAMILY)
    assert len(odbl) >= 111
