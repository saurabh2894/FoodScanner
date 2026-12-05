"""Batch label-terms-i1: 30 Wikidata rows and 1 NALT row (iron), all kind unplaced. SYNTHETIC cases."""
from __future__ import annotations

import pytest

from foodscan.pipeline import analyse_text


@pytest.mark.parametrize("term", ["red 40", "garam masala", "sorbic acid", "cocoa mass", "iron", "lime juice"])
def test_synthetic_a_listed_term_is_recognised_by_name_and_abstains(term):
    a = analyse_text(f"Ingredients: rice, {term}.", source="text")
    assert a.group is None and term in " ".join(a.unplaced).lower() and not a.unassessed


@pytest.mark.parametrize("text", ["milk and cream", "Edible Vegetable Oil (palm, coconut)", "Spices & Condiments"])
def test_synthetic_terms_left_out_of_i1_keep_their_old_parsing(text):
    # cream, coconut and condiments were tried and left out: naming them split pinned compound phrases or changed pinned groups
    a = analyse_text(f"Ingredients: rice, {text}.", source="text")
    assert not any(u.lower() in ("cream", "coconut", "condiments") for u in a.unplaced)
