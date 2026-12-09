"""fruit-pulp-rule (2026-12-09).

"<fruit or vegetable> pulp" is the crushed food itself, so it reads as the head food: one rule for
every fruit, not one alias per fruit. This is the general fix behind the measured India-corpus term
"mango pulp" (21 labels); tests/test_tamarind_24.py holds the line that all plain-fruit rows behave
the same. Only the exact " pulp" tail is covered: juice, concentrate and powder keep their own rows.
"""
from __future__ import annotations

from foodscan.classify import lookup
from foodscan.pipeline import analyse_text


def run(t):
    return analyse_text(f"Ingredients: {t}.", source="text")


def test_synthetic_every_plain_fruit_pulp_reads_as_its_fruit():
    for fruit in ("Mango", "Tamarind", "Java-plum"):
        assert run(f"{fruit} pulp").group == 1, fruit                       # plain fruit, nothing added
        assert run(f"{fruit} pulp, sugar").group == 3, fruit                 # fruit with sugar added
    for head in ("mango", "tamarind"):
        row = lookup(f"{head} pulp")
        assert row is not None and row["kind"] in ("fruit", "vegetable") and row["term"] == head, head


def test_synthetic_a_nested_same_food_bracket_still_resolves():
    assert run("Mango pulp (Mango)").group == 1


def test_synthetic_the_rule_does_not_invent_food():
    # no fruit head, so nothing is placed: the term stays unrecognised rather than borrowing a placement
    a = run("Wood pulp")
    assert not a.answered and "not in the local vocabulary" in (a.reason or "")


def test_synthetic_only_the_pulp_tail_is_covered():
    for form in ("Mango juice", "Mango concentrate"):
        assert lookup(form.lower()) is None, form
    assert run("Mango juice").group is None and run("Mango concentrate").group is None
