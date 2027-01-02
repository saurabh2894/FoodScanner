"""Coverage numbers for a labels file, reproducible inside the repo.

Input: a JSON list of {"code", "name", "text"} rows (the label format used for the frozen label corpora). Each `text` is analysed with this build's
classifier on the text path (no OCR, no tesseract). Printed, in this order and shape (plain text, one figure per line):

  labels: N                      food labels in the file: the same total evaluate.py uses for coverage
  cosmetic_excluded: N           rows routed away as cosmetic or personal care (cosmetic.py); in no other figure
  items: N                       ingredient items read across all labels (Analysis.completeness["assessed"]["items"])
  not_assessed: N                items the engine could not judge (Analysis.completeness["assessed"]["not_assessed"]: unrecognised, unplaced, bracket
                                 or colon items needing review)
  recognition_pct: P             100 * (items - not_assessed) / items, one decimal; "n/a" when there are no items
  labels_with_group: N           labels whose analysis answered with a NOVA group (the rest abstained)
  top_unrecognised (20):         then up to 20 lines "<labels>\t<string>": the unrecognised ingredient strings (Analysis.unassessed, lowercased,
                                 whitespace collapsed) with the number of DISTINCT labels that carry each, most frequent first, ties alphabetical.
                                 The engine's own group-name note ("X (group name; its contents were assessed separately)") is left out: it is the
                                 engine's words, not label text, and the group's contents are already counted as items of their own.

The recognition figure is a count of items, not a claim that a classification is right. Read-only: it edits no file, resource table or engine code.
No network, no downloads, standard library plus the repo's own `foodscan` package.

Exit codes: 0 ok; 1 error (unreadable file or not a list of label rows).
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from foodscan.pipeline import analyse_text  # noqa: E402

TOP = 20
# The engine adds its own note to the group names it expanded ("Filling (group name; its contents were assessed separately)").
# That string is the engine talking, not label text, so it is never listed as an unrecognised ingredient: the same filter is
# already applied by scripts/mine_unassessed.py and by the web preview's display. The group's contents are counted as items in
# their own right, so nothing is lost from the recognition figure.
GROUP_NAME_NOTE = "(group name; its contents were assessed separately)"


def load_labels(path: Path) -> list[dict]:
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not all(isinstance(r, dict) and isinstance(r.get("text"), str) for r in rows):
        raise ValueError('expected a JSON list of {"code", "name", "text"} rows with a text string')
    return rows


def coverage(rows: list[dict]) -> dict:
    items = not_assessed = with_group = 0
    seen_in: Counter = Counter()
    cosmetic = 0
    for r in rows:
        a = analyse_text(r["text"], source="text")
        if a.product_type == "cosmetic":
            cosmetic += 1
            continue
        assessed = a.completeness["assessed"]
        items += assessed["items"]
        not_assessed += assessed["not_assessed"]
        with_group += a.group is not None
        for term in {" ".join(u.lower().split()) for u in a.unassessed if GROUP_NAME_NOTE not in u}:      # once per label
            seen_in[term] += 1
    top = sorted(seen_in.items(), key=lambda kv: (-kv[1], kv[0]))[:TOP]
    return {"labels": len(rows) - cosmetic, "cosmetic_excluded": cosmetic, "items": items, "not_assessed": not_assessed, "labels_with_group": with_group, "top": top,
            "recognition_pct": f"{100 * (items - not_assessed) / items:.1f}" if items else "n/a"}


def render(c: dict) -> str:
    lines = [f"labels: {c['labels']}", f"cosmetic_excluded: {c['cosmetic_excluded']}", f"items: {c['items']}", f"not_assessed: {c['not_assessed']}", f"recognition_pct: {c['recognition_pct']}",
             f"labels_with_group: {c['labels_with_group']}", f"top_unrecognised ({TOP}):"]
    lines += [f"{n}\t{term}" for term, n in c["top"]]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("labels", type=Path, help='JSON list of {"code", "name", "text"} rows')
    args = ap.parse_args(argv)
    try:
        rows = load_labels(args.labels)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(render(coverage(rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
