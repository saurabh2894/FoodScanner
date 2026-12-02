"""smoked-fish-g3-1 (recognition-only coverage): an explicitly named smoked fish alone is Group 3 (FAO Group 3 prose 'smoked fish'; identity FDC SR Legacy); every other form abstains."""
import csv
from pathlib import Path
import pytest
from foodscan.pipeline import analyse_text

ROOT = Path(__file__).resolve().parent.parent
STAGED = [r["term"] for r in csv.DictReader((ROOT / "evaluation" / "smoked_fish_24" / "staged_rows.csv").open(newline=""))]


def run(t):
    return analyse_text(f"Ingredients: {t}.", source="text")


def test_staged():
    assert STAGED == ["smoked haddock", "smoked salmon", "smoked whitefish", "smoked sturgeon", "kippered herring"]


@pytest.mark.parametrize("t", STAGED)
def test_sole_plain_is_group3(t):
    a = run(t.capitalize())
    assert a.answered and a.group == 3


# cuts-27e: "smoked X fillets" is a cut of a smoked fish and now resolves to Group 3 (FAO Table 1 Group 1 cuts example + Group 3 smoked fish); see test_cuts_27e.py
FORMS = ["{}, Salt", "{} (Atlantic)", "{} powder", "Canned {}", "Salted {}", "{} pate", "{} spread", "Raw {}", "Milk, {}", "{}, Dill", "{} flavour", "Dried {}"]


@pytest.mark.parametrize("t", STAGED)
@pytest.mark.parametrize("f", FORMS)
def test_other_forms_never_group3(t, f):
    a = run(f.format(t.capitalize()))
    assert not (a.answered and a.group == 3)


def test_neighbours_unchanged():
    # smoked-cured-27d: smoked trout and smoked chicken now resolve to Group 3 on scoped rows (FAO Table 1 Group 3 "meats and fish that are salted, dried, cured or smoked"); see test_smoked_cured_27d.py
    assert run("Haddock").group == 1 and run("Dried haddock").group == 3
    for n in ["Salmon", "Herring", "Smoked paprika"]:
        a = run(n)
        assert not a.answered or a.group is None
