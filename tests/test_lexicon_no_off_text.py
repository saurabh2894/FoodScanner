"""licence-guard-1: lexicon.csv is MIT, so no row in it may carry Open Food Facts (ODbL) text or a pointer
to that taxonomy. The six game-meat rows (emu, elk, horse, beaver, squirrel, muskrat) named an OFF name list
as their lead source; that provenance note now names no product and states that no data or text from the
list is stored or used. Placement and naming on those rows rest on FAO 2019 (placement) and FDC CC0 (naming)."""
import csv
from pathlib import Path

import pytest

RES = Path(__file__).resolve().parents[1] / "src" / "foodscan" / "resources"

BANNED = ("open food facts", "openfoodfacts", "odbl", "off-derived")
GAME_MEAT = ("emu", "elk", "horse", "beaver", "squirrel", "muskrat")


def rows(name):
    return list(csv.DictReader((RES / name).open(encoding="utf-8", newline="")))


def test_no_lexicon_row_carries_off_text():
    hits = []
    for r in rows("lexicon.csv"):
        low = r["source"].lower()
        for needle in BANNED:
            if needle in low:
                hits.append((r["term"], needle))
    assert hits == [], hits


@pytest.mark.parametrize("term", GAME_MEAT)
def test_game_meat_rows_keep_open_sources(term):
    (r,) = [x for x in rows("lexicon.csv") if x["term"] == term]
    assert r["kind"] == "whole_food"
    for needle in ("FAO 2019", "FDC (CC0 1.0)", "class-instance"):
        assert needle in r["source"], needle
    assert "no data or text from that list is stored or used" in r["source"]
