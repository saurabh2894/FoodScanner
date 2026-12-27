"""Declared role of an additive code (roles.py): read from the SCANNED label's own wording for the entry, never from the code.
Role-scoped wording cites the NOVA method text that was read (FAO 2019, Monteiro et al.). Display only: no classification depends on it."""
import pytest

from foodscan import roles
from foodscan.pipeline import analyse_text


def a(t):
    return analyse_text(t, source="text")


def use(text, code):
    return next(u for u in a(text).ins_mappings if u.code == code)


def test_declared_class_is_shown_per_label_wording():
    u = use("Ingredients: Water, Sugar, Acidity Regulator (INS 330), Antioxidant (INS 392).", "330")
    assert u.declared == "Acidity Regulator" and u.declared_roles == ("acidity regulator",)
    assert u.role_notes[0] == 'Declared on the label as: "Acidity Regulator".'
    assert use("Ingredients: Water, Sugar, Acidity Regulator (INS 330), Antioxidant (INS 392).", "392").declared_roles == ("antioxidant",)


def test_same_code_two_labels_two_declared_classes():
    t1 = use("Ingredients: Rice, salt, Thickeners (INS 508).", "508")
    t2 = use("Ingredients: Rice, salt, Salt substitute (INS 508).", "508")
    t3 = use("Ingredients: Rice, salt, Acidity Regulator (INS 508).", "508")
    assert t1.declared_roles == ("thickener",) and t2.declared_roles == ("salt substitute",) and t3.declared_roles == ("acidity regulator",)
    assert t1.role_notes != t2.role_notes != t3.role_notes


def test_codes_whose_label_declares_no_class_stay_bare():
    # UPDATED (ins-coverage-2): INS 508 is now a mapped code (potassium chloride); the unmapped probe moved to INS 501(i).
    u = use("Ingredients: Rice, salt, Potassium carbonate (INS 501(i)).", "501(i)")
    assert u.declared is None and u.declared_roles == () and u.role_notes == [] and u.role_label is None
    assert u.ref_name == "Potassium Carbonate"          # name from the JECFA page, effect unknown


def test_preservative_and_antioxidant_get_the_role_scoped_no_marker_wording_with_source():
    for text, role in [("Ingredients: Water, Preservative (INS 211).", "preservative"), ("Ingredients: Water, Antioxidant (INS 300).", "antioxidant")]:
        u = a(text).ins_mappings[0]
        note = u.role_notes[-1]
        assert note.startswith(f"Declared as {role}: no Group 4 marker detected for this role per Monteiro et al. 2019, FAO")
        assert "does not by itself separate the groups" in note       # the source mentions these additives in Group 3 and in the Group 4 definition
        assert "never" not in note.lower()


def test_unsupported_classes_never_get_the_no_marker_wording():
    for cls in ["Acidity Regulator", "Stabilizer", "Anticaking Agent", "Raising Agent", "Salt substitute"]:
        # UPDATED (ins-coverage-1): the probe code moved from INS 330 (now mapped as an acidity regulator, so declared classes would be checked against it) to INS 508, which stays unmapped.
        # UPDATED (ins-coverage-2): probe code moved again, INS 508 -> INS 501(i) (508 is now mapped).
        u = a(f"Ingredients: Water, {cls} (INS 501(i)).").ins_mappings[0]
        assert u.declared_roles, cls
        assert not any("no Group 4 marker detected" in n for n in u.role_notes), cls
        assert any("not named in the NOVA source read" in n for n in u.role_notes), cls


def test_classes_the_source_lists_for_group_4_say_so_and_state_what_this_tool_does():
    t = use("Ingredients: Rice, Thickeners (INS 508).", "508")
    assert "lists thickeners among the additive classes of ultra-processed foods" in t.role_notes[-1]
    # UPDATED (review-ui-5, owner wording request 2026-12-22): the note no longer describes how the tool is built
    # ("This tool counts that class on the label as a Group 4 marker"). The fact it carried - the class counts towards
    # Group 4 - is unchanged, so the assertion follows the wording, not the rule.
    assert "So naming it on the label counts towards Group 4." in t.role_notes[-1]     # thickeners became a strong marker (research/02 addendum, FAO 2019)
    c = use("Ingredients: Rice, Colour (INS 150d).", "150d")
    assert "lists colours among the additive classes" in c.role_notes[-1] and "So naming it on the label counts towards Group 4." in c.role_notes[-1]


def test_shared_entry_does_not_claim_a_role_per_code():
    us = a("Ingredients: Milk, Emulsifier & Stabilizers [INS 471, INS 407, INS 412].").ins_mappings
    assert {u.code for u in us} == {"471", "407", "412"}
    for u in us:
        assert u.declared_roles == ("emulsifier", "stabiliser")
        assert any("share this entry" in n for n in u.role_notes)


@pytest.mark.parametrize("phrase,codes", [
    ("emulsifier (INS 322 or INS 471)", {"322", "471"}),
    ("Emulsifier [INS 322  AND  INS 471]", {"322", "471"}),
    ("emulsifier (322 and 471)", {"322", "471"}),
    ("lecithin (INS 322 or INS 471)", {"322", "471"}),
    ("emulsifier (INS 322, INS 471 or INS 472e)", {"322", "471", "472e"}),
    ("emulsifier (INS 322 or INS 211)", {"322", "211"}),
])
def test_joined_additive_rows_keep_exact_source_phrase(phrase, codes):
    result = a(f"Ingredients: sugar, wheat flour, palm oil, {phrase}, salt, raising agent (INS 500).")
    rows = [u for u in result.ins_mappings if u.code in codes]
    assert {u.code for u in rows} == codes
    for row in rows:
        assert f'Declared on the label as: "{phrase}".' in row.role_notes
    if "211" not in codes:
        assert result.group == 4
        assert any(d.ingredient == " ".join(phrase.split()) for d in result.drivers)
    assert next(u for u in result.ins_mappings if u.code == "500").role_notes[0] == (
        'Declared on the label as: "raising agent".'
    )


def test_repeated_joined_entries_keep_their_own_spacing():
    first = "emulsifier (INS 322 or INS 471)"
    second = "emulsifier (INS 322  or  INS 471)"
    result = a(f"Ingredients: sugar, {first}, {second}, salt.")
    assert [u.declared for u in result.ins_mappings] == [first, first, second, second]


def test_joined_additive_browser_engine_matches_python():
    from scripts.parity_check import py_result, run_js

    texts = [
        "Ingredients: sugar, wheat flour, palm oil, emulsifier (INS 322 or INS 471), salt, raising agent (INS 500).",
        "Ingredients: sugar, Emulsifier [INS 322  AND  INS 471], salt.",
        "Ingredients: sugar, emulsifier (322 and 471), salt.",
        "Ingredients: sugar, lecithin (INS 322 or INS 471), salt.",
        "Ingredients: sugar, emulsifier (INS 322 or INS 471), emulsifier (INS 322  or  INS 471), salt.",
        "Ingredients: sugar, emulsifier (INS 322 or INS 211), salt.",
    ]
    pairs = [(text, "text") for text in texts]
    assert run_js(pairs) == [py_result(text, source) for text, source in pairs]


def test_filler_words_around_the_class_do_not_hide_it():
    assert a("Ingredients: Water, Food Colour (INS 150d).").ins_mappings[0].declared_roles == ("colour",)
    assert a("Ingredients: Water, Class II Preservative (INS 211).").ins_mappings[0].declared_roles == ("preservative",)
    assert a("Ingredients: Water, Natural and Synthetic Food Colours (INS 150d, INS 122).").ins_mappings[0].declared_roles == ("colour",)


@pytest.mark.parametrize("text", [
    "Ingredients: Water, Sugar, Acidity Regulator (INS 330), Preservative (INS 211).",
    "Ingredients: Rice, salt, Thickeners (INS 508).",
    "Ingredients: Rice, salt, Salt substitute (INS 501(i)).",   # UPDATED (ins-coverage-2): 508 is now mapped; probe moved to 501(i)
    "Ingredients: Milk, Emulsifier & Stabilizers [INS 471, INS 407, INS 412].",
    "Ingredients: Potato, oil, salt, Antioxidant (INS 392), Acidity Regulator (INS 330).",
    "Ingredients: Water, Sugar, Colour (INS 150d), Flavour.",
    "Ingredients: Refined wheat flour, Raising agents [INS 500(ii), INS 503(ii)], Stabilizer (INS 440).",
    "Ingredients: Water, Sugar, Class II Preservative (INS 211). Contains Permitted Natural Colour (INS 150d).",
])
def test_declared_roles_change_no_classification(text, monkeypatch):
    before = a(text)
    monkeypatch.setattr(roles, "declared_roles", lambda name: ())
    from foodscan import normalise
    monkeypatch.setattr(normalise, "_declared_roles", lambda name: ())
    after = a(text)
    assert (before.answered, before.group, before.reason) == (after.answered, after.group, after.reason)
    assert [(d.ingredient, d.detail) for d in before.drivers] == [(d.ingredient, d.detail) for d in after.drivers]
