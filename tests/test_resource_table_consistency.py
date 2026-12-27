"""Resource-table consistency guard: three silent inconsistencies must fail loudly. SYNTHETIC rules over the shipped tables, no row is edited to satisfy them.
 1. every synonyms.csv target resolves: a lexicon.csv term (lexicon_odbl.csv is read as part of it), a hyphen-flattened or singular form the engine's own lookup accepts,
    a markers.csv term, or another synonym's `from` (a chain);
 2. a row marked PROVISIONAL carries a real source note: at least four words beyond the word PROVISIONAL. "source missing" is the repo's honest state for a row whose source
    has not been found, so those words are allowed as long as the note says what is missing;
 3. every markers.csv row names a marker class from the known set and cites a research class: a research/NN file, a named external reference (FAO 2019, Fardet),
    or a parenthesised local decision tag of the form (name-NN), e.g. (beetroot-24);
 4. every lexicon.csv row placed in a group (any kind except unplaced and neutral) carries a placement clause in its source note (a "Group N" statement, a
    "Table 1" / "Table 3" reference or the word "clause"), and every unplaced row carries an abstention reason ("abstention reason")."""
from __future__ import annotations

import re

from foodscan.classify import lookup
from foodscan.tables import load_table

KNOWN_MARKER_CLASSES = {"derived_substance", "cosmetic_additive", "unlisted_additive", "ordinary_additive", "name_collision"}
RESEARCH_CITATION = re.compile(r"research/\d{2}|FAO 2019|Fardet|\([a-z][a-z0-9]*(?:-[a-z0-9]+)*-\d+[a-z]?\)")


def _terms(name):
    return {r["term"].strip().lower() for r in load_table(name)}


def test_every_synonym_target_exists_in_the_vocabulary():
    lex, markers = _terms("lexicon.csv"), _terms("markers.csv")
    synonyms = load_table("synonyms.csv")
    froms = {r["from"].strip().lower() for r in synonyms}
    dangling = []
    for r in synonyms:
        t = r["to"].strip().lower()
        if not ({t, t.replace("-", " ")} & (lex | markers | froms)) and not lookup(t.replace("-", " ")):
            dangling.append(f'{r["from"]} -> {r["to"]}')
    assert dangling == [], f"synonym rows whose target is not in lexicon.csv, markers.csv or another synonym: {dangling}"


def test_provisional_rows_carry_a_source_note():
    thin = []
    for name, key in (("lexicon.csv", "term"), ("synonyms.csv", "from"), ("markers.csv", "term")):
        for r in load_table(name):
            s = r["source"]
            if "PROVISIONAL" not in s:
                continue
            note = re.sub(r"PROVISIONAL|[^A-Za-z0-9]+", " ", s).split()
            if len(note) < 4:
                thin.append(f"{name}: {r[key]}")
    assert thin == [], f"PROVISIONAL rows without a source note: {thin}"


def test_every_marker_row_cites_a_research_class():
    bad = [r["term"] for r in load_table("markers.csv") if r["marker_class"] not in KNOWN_MARKER_CLASSES or not RESEARCH_CITATION.search(r["source"])]
    assert bad == [], f"markers.csv rows without a known marker class and a research citation: {bad}"


PLACEMENT_CLAUSE = re.compile(r"[Gg]roup\s*[1-4]\b|Table [13]\b|\bclause\b|\bno group\b")


def test_placed_rows_carry_a_placement_clause_and_unplaced_rows_an_abstention_reason():
    rows = load_table("lexicon.csv")                                        # includes lexicon_odbl.csv, as the loader reads it
    no_clause = [r["term"] for r in rows if r["kind"] not in ("unplaced", "neutral") and not PLACEMENT_CLAUSE.search(r["source"])]
    no_reason = [r["term"] for r in rows if r["kind"] == "unplaced" and "abstention reason" not in r["source"]]
    assert no_clause == [], f"placed lexicon rows without a placement clause in the source note: {no_clause}"
    assert no_reason == [], f"unplaced lexicon rows without an abstention reason: {no_reason}"
