"""Count head terms three ways: lexicon rows, strict placed rows, and canonical placed heads.

Canonical means spelling, singular/plural and canned/tinned variants of one food collapse into one head (they are recognised phrasings, not distinct foods).
Rows whose source starts with "RECOGNITION-ONLY" (a generic label of species rows that already exist) are placed rows but are excluded from the canonical head count and reported separately.
Name-only (unplaced), culture and neutral rows never count as placed.

Placed rows are also split by inference level. A row is class-instance when its source states
"inference level: class-instance": the term's identity is named exactly by an openly licensed
source, and the placement follows from that source's own class rather than a named placement
clause. The headline count is the clause-backed rows; labelled class-instance rows are counted
apart so the headline never leans on inference. A canonical head is class-instance only when
every row in its cluster is. The split covers placed rows that are heads: clause-backed plus
class-instance plus recognition-only equals the strict placed row count.
"""
import collections
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NON_PLACED = {"unplaced", "culture", "neutral"}


def norm(t: str) -> str:
    t = t.lower().replace("tinned", "canned").replace("-", " ")
    t = re.sub(r"ise\b", "ize", t).replace("colour", "color").replace("flavour", "flavor").replace("yoghurt", "yogurt")

    def sing(x):
        if x.endswith("ies") and len(x) > 4:
            return x[:-3] + "y"
        if x.endswith("oes"):
            return x[:-2]
        if x.endswith("ss") or x.endswith("us"):
            return x
        if x.endswith("s") and len(x) > 3:
            return x[:-1]
        return x
    return " ".join(sing(x) for x in t.split())


CLASS_INSTANCE_MARK = "inference level: class-instance"


def is_class_instance(row: dict) -> bool:
    return CLASS_INSTANCE_MARK in row["source"].lower()


def counts():
    rows = list(csv.DictReader((ROOT / "src/foodscan/resources/lexicon.csv").open(newline="")))
    placed = [r for r in rows if r["kind"] not in NON_PLACED]
    groups = collections.defaultdict(list)
    recog = [r["term"] for r in placed if r["source"].startswith("RECOGNITION-ONLY")]
    placed_heads = [r for r in placed if not r["source"].startswith("RECOGNITION-ONLY")]
    for r in placed_heads:
        groups[norm(r["term"])].append(r)
    class_rows = [r for r in placed_heads if is_class_instance(r)]
    clause_rows = [r for r in placed_heads if not is_class_instance(r)]
    class_heads = [k for k, v in groups.items() if all(is_class_instance(r) for r in v)]
    return {
        "rows": len(rows),
        "placed_rows": len(placed),
        "canonical_placed": len(groups),
        "clause_placed_rows": len(clause_rows),
        "class_instance_placed_rows": len(class_rows),
        "clause_canonical_placed": len(groups) - len(class_heads),
        "class_instance_canonical_placed": len(class_heads),
        "recognition_only": recog,
        "variant_clusters": {k: [r["term"] for r in v] for k, v in groups.items() if len(v) > 1},
    }


if __name__ == "__main__":
    c = counts()
    print(f"lexicon rows {c['rows']}; strict placed rows {c['placed_rows']}; canonical placed heads {c['canonical_placed']}; recognition-only placed rows (excluded) {len(c['recognition_only'])}")
    print(
        f"placed rows by inference level (recognition-only {len(c['recognition_only'])}): clause-backed {c['clause_placed_rows']}, "
        f"labelled class-instance {c['class_instance_placed_rows']}"
    )
    print(
        f"canonical placed heads by inference level: clause-backed {c['clause_canonical_placed']}, "
        f"labelled class-instance {c['class_instance_canonical_placed']}"
    )
    for k, v in sorted(c["variant_clusters"].items()):
        print(f"  {k}: {', '.join(v)}")
    sys.exit(0)
