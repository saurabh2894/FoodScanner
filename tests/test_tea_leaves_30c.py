"""tea-leaves-30c: 'tea leaves' is recognised as the existing tea row (Group 1).

Hold reversed from test_tea_coffee_rows_1 ("Tea Leaves" stayed unrecognised). Reason: the hold said the leaf form had no
admissible identity; Wikidata Q32022234 (CC0 1.0, https://www.wikidata.org/wiki/Q32022234) carries the English label exactly
"tea leaves", and the user set open licence as the admissibility rule (relayed by main, 2026-12-02 8:20 PM IST). Placement is unchanged: FAO 2019 Table 1 Group 1 p.11
"tea, coffee, and drinking water". Recognition routing only; forms with extra markers keep their own rules.
"""
import pytest
from foodscan import pipeline
from foodscan.classify import classify_items


def g(t):
    r = classify_items([t])
    return r.group if hasattr(r, "group") else r[0]


def test_tea_leaves_is_group_1():
    assert classify_items(["Tea Leaves"]).group == 1
    assert classify_items(["tea leaves"]).group == classify_items(["tea"]).group


@pytest.mark.parametrize("t", ["Tea Leaves, Sugar", "Tea Leaves, Salt"])
def test_lists_follow_tea_rules(t):
    assert classify_items([t.split(", ")[0], t.split(", ")[1]]).group == 3


@pytest.mark.parametrize("t", ["Tea Leaves, Flavour", "Tea Leaves, Natural Flavour", "Tea Leaves, Maltodextrin"])
def test_additive_lists_are_group_4(t):
    a, b = t.split(", ", 1)
    assert classify_items([a, b]).group == 4


@pytest.mark.parametrize("t", ["Instant Tea Leaves", "Decaffeinated Tea Leaves", "Tea Leaves Extract", "Tea Leaves (Camellia Sinensis)", "Herbal Tea Leaves"])
def test_held_forms_do_not_resolve_to_group_1(t):
    assert classify_items([t]).group in (None, 4) and classify_items([t]).group != 1
