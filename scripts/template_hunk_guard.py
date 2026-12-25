"""template-hunk-guard-1: list every line a template change removes from the base branch.

Run before merging any change to web_preview/template.html:

    python scripts/template_hunk_guard.py --base origin/release

It prints each non-blank line the base has and the working file does not, and exits 1 when there are any, so a
hunk that a stale copy silently dropped cannot pass as a normal edit. Pass --allow to accept removals you made on
purpose; the list still prints.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = "web_preview/template.html"


def base_text(ref: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{ref}:{FILE}"], capture_output=True, text=True, check=True).stdout


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="origin/release")
    ap.add_argument("--allow", action="store_true", help="exit 0 even when lines were removed")
    args = ap.parse_args()
    old = [ln.rstrip() for ln in base_text(args.base).splitlines() if ln.strip()]
    new = {ln.rstrip() for ln in (ROOT / FILE).read_text(encoding="utf-8").splitlines()}
    removed = [ln for ln in old if ln not in new]
    if not removed:
        print(f"no lines removed from {FILE} against {args.base}")
        return 0
    print(f"{len(removed)} line(s) present in {args.base} are gone from {FILE}:")
    for ln in removed:
        print("  - " + ln.strip()[:160])
    return 0 if args.allow else 1


if __name__ == "__main__":
    sys.exit(main())
