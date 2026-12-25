"""hint-parse-1: the reason line and the shopper hint line read one parse of the engine's hint detail.

`weakEntries` (the reason line in REASON_RULES) and `weakHintLine` (the hint line in the shopper summary) used to
parse the same engine string twice: split on "; ", split each entry on " -> ", split the facts on " and ", and drop
a fact of the form `INS <code> (...)` when the item already shows that code. A change to one copy could leave the
other saying something different about the same item.

Both now read `hintEntries()`. The outputs below are pinned together: if either line's reading of an entry changes,
this test fails by name, so the two lines cannot be changed apart.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "web_preview" / "template.html"

SCRIPT = r"""
const fs = require("node:fs"), vm = require("node:vm");
const src = fs.readFileSync(process.argv[1], "utf8");
function sliceFrom(s, start) {
  let depth = 0;
  for (let i = start; i < s.length; i++) {
    if (s[i] === "{") depth++;
    else if (s[i] === "}") { depth--; if (!depth) return s.slice(start, i + 1); }
  }
  throw new Error("unbalanced block at " + start);
}
function fn(s, name) {
  const at = s.indexOf("function " + name + "(");
  if (at < 0) throw new Error(name + " is missing from template.html");
  const open = s.indexOf("{", at);
  return s.slice(at, open) + sliceFrom(s, open);
}
function obj(s, name) {
  const at = s.indexOf("var " + name + " = {");
  if (at < 0) throw new Error(name + " is missing from template.html");
  const open = s.indexOf("{", at);
  return s.slice(at, open) + sliceFrom(s, open) + ";";
}
const code = [obj(src, "KIND_WORDS"), fn(src, "plainDetail"), fn(src, "hintEntries"),
              fn(src, "weakEntries"), fn(src, "weakHintLine")].join("\n");
const box = {};
vm.runInNewContext(code + "\n;this.weakEntries = weakEntries; this.weakHintLine = weakHintLine;", box);
const details = JSON.parse(process.argv[2]);
console.log(JSON.stringify(details.map((detail) => ({
  detail,
  entries: box.weakEntries(detail),
  hint: box.weakHintLine(detail)
}))));
"""

# Real engine detail strings (the shapes in evaluation/*, from classify.py and foodscan.js), plus the drop case.
CASES = [
    'Pectin (INS 440) -> "pectin" (ordinary_additive)',
    'Pectin (INS 440) -> "pectin" (ordinary_additive); Xanthan Gum -> "xanthan gum" (ordinary_additive)',
    'Antioxidant (Natural Tocopherol) -> "antioxidant" (unlisted_additive)',
    'INS 330 & INS 260 -> INS 260 (not in local mapping)',
    'Pectin (INS 440) -> "pectin" (ordinary_additive); Rice -> "rice" (name_collision)',
    'plain entry with no arrow',
]

EXPECTED = [
    # one ordinary additive: the reason line names the fact, the hint line names the item and why it did not decide
    ('Pectin (INS 440): "pectin" (a common additive)', 'Pectin (INS 440), an ordinary additive'),
    # two ordinary additives: both stay on the hint line, in engine order
    ('Pectin (INS 440): "pectin" (a common additive); Xanthan Gum: "xanthan gum" (a common additive)',
     'Pectin (INS 440), an ordinary additive; Xanthan Gum, an ordinary additive'),
    # any other kind is not an ordinary additive, so the hint line stays empty and the reason line still names it
    ('Antioxidant (Natural Tocopherol): "antioxidant" (an additive with no rule here)', ''),
    # the code fact repeats the item's own code, so it is dropped; with nothing left the first fact is kept
    ('INS 330 & INS 260: INS 260 (not in local mapping)', ''),
    # one plain entry stops the hint line, but the reason line still carries both entries
    ('Pectin (INS 440): "pectin" (a common additive); Rice: "rice" (a name that can mean different things)', ''),
    # an entry with no arrow is plain text
    ('plain entry with no arrow', ''),
]


def _function_source(text: str, name: str) -> str:
    at = text.index("function " + name + "(")
    start = text.index("{", at)
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[at:i + 1]
    raise AssertionError(name + " is not closed in template.html")


def test_both_lines_read_the_one_parse_and_their_outputs_stay_pinned():
    text = TEMPLATE.read_text(encoding="utf-8")

    # the four parsing steps exist once: only hintEntries splits an entry on " -> "
    assert text.count('indexOf(" -> ")') == 1, "hint parsing is written more than once in template.html"
    assert "hintEntries(detail)" in _function_source(text, "weakEntries")
    assert "hintEntries(detail)" in _function_source(text, "weakHintLine")

    if shutil.which("node") is None:
        pytest.skip("needs node to run the template's own functions")
    r = subprocess.run(["node", "-e", SCRIPT, str(TEMPLATE), json.dumps(CASES)],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-600:]
    got = json.loads(r.stdout.strip().splitlines()[-1])

    assert [(row["entries"], row["hint"]) for row in got] == EXPECTED
