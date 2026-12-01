"""Spec 03 T-104 / T-105 inventory of the lane blocks (the Python templates and the Lean blocks).

    OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= flock /tmp/olympiad-phaseB-local.lock \
        ./.venv/bin/python scripts/trace_design/spec03_inventory.py [--seeds 6]

Writes
- ignored/spec03/templates.jsonl: one line per (stage, lane) Python key and template of
  `lane_spec.python_templates` (the 4,827 of the spec: a block with several lanes counts once per lane);
- ignored/spec03/lean_blocks.jsonl: one line per (stage, lane) Lean key (the 424);
- ignored/spec03/inventory.json: the tables op-inventory.md is written from;
and prints the counts. Question words per call pattern come from real draws: seeds 1..N of every stage
with a Python key, drawn on the training path (`draw.Drawer.draws_at`, every generator), filled with
`lane_spec.fill_variants` (every program variant), each filled body's pattern keyed to its question.
"""
from __future__ import annotations

import argparse
import ast
import collections
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from olympiad_data.tool_records import api_surface as AS  # noqa: E402
from olympiad_data.tool_records import lane_spec as LS  # noqa: E402
from olympiad_data.tool_records.family import load_family  # noqa: E402

OUT = ROOT / "ignored/spec03"


def pattern(body: str) -> tuple:
    """The call pattern: sorted `api_surface.uses` names plus the bare names of builtin calls."""
    calls = {n.func.id for n in ast.walk(ast.parse(body)) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    return tuple(sorted({u.name for u in AS.uses(body)} | calls))


def rel(p) -> str:
    return str(Path(p).resolve().relative_to(ROOT))


# ---------------------------------------------------------------- Lean statement forms and recipes

def conclusion(sig: str) -> str:
    """The proposition of `theorem t <binder groups> : <conclusion> := by`."""
    s = sig.strip()
    s = s[len("theorem t"):] if s.startswith("theorem t") else s
    s = s.rsplit(":= by", 1)[0].strip()
    i = 0
    while True:
        while i < len(s) and s[i] == " ":
            i += 1
        if i < len(s) and s[i] in "({[⟨":
            depth, j = 0, i
            while j < len(s):
                if s[j] in "({[⟨":
                    depth += 1
                elif s[j] in ")}]⟩":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            i = j + 1
            continue
        break
    if not s[i:].startswith(":"):
        raise ValueError(f"no ` : ` after the binders of {sig[:80]!r}")
    return s[i + 1:].strip()


_TOP_OPS = ["↔", "→", "∨", "∧", "≠", "=", "≤", "≥", "<", ">", "∣", "∈", "∉", "≡"]


def statement_form(concl: str) -> str:
    c = concl.strip()
    m = re.match(r"(IsLeast|IsGreatest|IsLUB|IsGLB)\b", c)
    if m:
        return m.group(1)
    for q, name in (("¬ ∃", "¬∃"), ("¬∃", "¬∃"), ("∃!", "∃!"), ("∃", "∃"), ("∀", "∀")):
        if c.startswith(q):
            return name
    depth, found = 0, {}
    i = 0
    while i < len(c):
        ch = c[i]
        if ch in "([{⟨":
            depth += 1
        elif ch in ")]}⟩":
            depth -= 1
        elif depth == 0:
            for op in _TOP_OPS:
                if c.startswith(op, i) and not (op in "<>" and c[i:i + 2] in ("<;", "<|")):
                    found.setdefault(op, i)
                    break
        i += 1
    for op in _TOP_OPS:  # lowest precedence first
        if op in found:
            lhs = c[:found[op]].strip()
            if op == "=" and lhs.startswith("{"):
                return "set ="
            return f"rel {op}"
    if c.startswith("¬"):
        return "¬"
    head = re.match(r"\(?\s*([A-Za-z_][\w.]*)", c)
    return f"pred {head.group(1)}" if head else "other"


CORE_TACTICS = ["decide +kernel", "decide", "norm_num", "simp_all", "simp", "nlinarith", "linarith", "linear_combination",
                "omega", "ring_nf", "ring", "field_simp", "positivity", "interval_cases", "fin_cases", "induction", "aesop",
                "gcongr", "polyrith", "tauto", "push_cast", "native_decide", "rfl"]


def recipe(lines: list) -> tuple:
    """The core tactics a proof uses anywhere in its lines (also inside `by ...` terms)."""
    found = set()
    text = "\n".join(lines)
    for t in CORE_TACTICS:
        pat = r"(?<![\w.])" + re.escape(t) + r"(?![\w!?])"
        if t in ("decide", "simp", "ring"):  # the longer name takes precedence
            longer = {"decide": ["decide +kernel"], "simp": ["simp_all", "simp_rw"], "ring": ["ring_nf"]}[t]
            stripped = text
            for lg in longer:
                stripped = stripped.replace(lg, " ")
            if re.search(pat, stripped):
                found.add(t)
            continue
        if re.search(pat, text):
            found.add(t)
    return tuple(sorted(found, key=CORE_TACTICS.index))


# ---------------------------------------------------------------- question words

STOP = set("""the a an of to in and or is are be for with that this what which find compute determine give work out
value answer use using python lean write solve it its as by at on from into than then there these those your you
each every all any one two three first second only such given let where when how many much does do not no yes
state stated show number numbers result results express expressed following following tool code program run""".split())


def question_words(q: str) -> set:
    t = re.sub(r"\$[^$]*\$", " ", q)
    t = re.sub(r"[\[{(][^\]})]*[\]})]", " ", t)
    return {w for w in re.findall(r"[a-z]+", t.lower()) if len(w) >= 3 and w not in STOP}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=12)
    args = ap.parse_args()
    fam = load_family()

    # ---- T-104: Python templates
    rows, pats = [], collections.defaultdict(lambda: {"templates": 0, "stages": set(), "lanes": set(), "example": None, "shapes": set()})
    for (stage, lane), by in sorted(fam.blocks.items()):
        block = by.get("python")
        if block is None:
            continue
        for i, t in enumerate(LS.python_templates(block.body)):
            probe = AS._probe_template(t)
            shp, pat = AS.program_shape(probe), pattern(probe)
            rows.append({"stage": stage, "lane": lane, "where": f"{rel(block.path)}:{block.line}", "index": i,
                         "template": t, "shape": shp, "pattern": list(pat)})
            p = pats[pat]
            p["templates"] += 1
            p["stages"].add(stage)
            p["lanes"].add((stage, lane))
            p["shapes"].add(shp)
            if p["example"] is None or len(t) < len(p["example"][0]):
                p["example"] = (t, f"{stage} `{lane}`")
    with open(OUT / "templates.jsonl", "w") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    shapes = collections.Counter(r["shape"] for r in rows)
    print(f"T-104 python keys {sum(1 for v in fam.blocks.values() if 'python' in v)} templates {len(rows)} "
          f"shapes {len(shapes)} (once {sum(1 for c in shapes.values() if c == 1)}) patterns {len(pats)} "
          f"callables {len(set().union(*map(set, pats)))}")

    # ---- question words from real draws
    from olympiad_data.tool_records.draw import Drawer

    drawer = Drawer()
    q_by_pat = collections.defaultdict(list)
    fill_fail, draw_fail, filled = collections.Counter(), collections.Counter(), 0
    py_stages = sorted({s for (s, _), by in fam.blocks.items() if "python" in by}, key=lambda s: [int(x) for x in s.split(".")])
    for stage in py_stages:
        for seed in range(1, args.seeds + 1):
            for j in range(len(drawer.generator_names(stage))):
                try:
                    d = drawer.draw(stage, seed, j)
                except Exception as exc:  # noqa: BLE001  counted and reported below, never dropped silently
                    draw_fail[f"{stage}: {type(exc).__name__}"] += 1
                    continue
                block = fam.blocks.get((stage, d.lane), {}).get("python")
                if block is None:
                    continue
                try:
                    fills = LS.fill_variants(block, d.question, d.answer)
                except LS.TemplateError as exc:
                    fill_fail[f"{getattr(exc, 'code', type(exc).__name__)}"] += 1
                    continue
                filled += 1
                # the pattern of the TEMPLATE the fill used (the inventory key), not of the filled body:
                # a fill can add a call the probe does not have (a fraction slot becomes `sympy.Rational(...)`)
                for b in {pattern(AS._probe_template(f.template)) for f in fills}:
                    q_by_pat[b].append(d.question)
    print(f"question words: {filled} filled draws, fill failures {dict(fill_fail)}, draw failures {sum(draw_fail.values())}")
    df = collections.Counter()
    words_by_pat = {}
    for pat, qs in q_by_pat.items():
        c = collections.Counter()
        for q in qs:
            c.update(question_words(q))
        words_by_pat[pat] = (c, len(qs))
        df.update(c.keys())
    n_p = max(len(words_by_pat), 1)

    def top_words(pat):
        if pat not in words_by_pat:
            return []
        c, n = words_by_pat[pat]
        score = {w: (k / n) * math.log(1 + n_p / df[w]) for w, k in c.items() if k / n >= 0.2}
        return [w for w, _ in sorted(score.items(), key=lambda kv: (-kv[1], kv[0]))[:6]]

    table = []
    for pat, p in sorted(pats.items(), key=lambda kv: (-kv[1]["templates"], kv[0])):
        table.append({"pattern": list(pat), "templates": p["templates"], "shapes": len(p["shapes"]),
                      "lanes": len(p["lanes"]), "stages": sorted(p["stages"], key=lambda s: [int(x) for x in s.split(".")]),
                      "example": p["example"][0], "example_lane": p["example"][1],
                      "question_draws": words_by_pat.get(pat, (None, 0))[1], "words": top_words(pat)})
    no_draw = [t for t in table if not t["question_draws"]]
    print(f"patterns without a filled draw in seeds 1-{args.seeds}: {len(no_draw)}")

    # ---- T-105: Lean blocks
    lean_rows = []
    for (stage, lane), by in sorted(fam.blocks.items()):
        block = by.get("lean")
        if block is None:
            continue
        sigs = [("(value)" if "value" in block.kinds() else "(claim)", s) for s in block.list("signature")]
        sigs += [(label, s) for label, ss in block.verdicts().items() for s in ss]
        forms = sorted({statement_form(conclusion(s)) for _, s in sigs})
        proofs = [ln for by_s in block.proofs().values() for lines in by_s.values() for ln in lines]
        refutes = [ln for lines in block.refutes().values() for ln in lines]
        kind = " ".join(sorted(block.kinds()))
        lean_rows.append({"stage": stage, "lane": lane, "where": f"{rel(block.path)}:{block.line}", "kind": kind,
                          "statement_forms": forms, "statement_cluster": f"{kind}: {' + '.join(forms)}",
                          "recipe": list(recipe(proofs)), "recipe_cluster": " + ".join(recipe(proofs)) or "(structural only)",
                          "refute_recipe": list(recipe(refutes)), "signatures": [s for _, s in sigs], "proof_lines": proofs})
    with open(OUT / "lean_blocks.jsonl", "w") as fh:
        for r in lean_rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    st_cl = collections.Counter(r["statement_cluster"] for r in lean_rows)
    rc_cl = collections.Counter(r["recipe_cluster"] for r in lean_rows)
    print(f"T-105 lean keys {len(lean_rows)} kinds {dict(collections.Counter(r['kind'] for r in lean_rows))} "
          f"statement clusters {len(st_cl)} recipe clusters {len(rc_cl)}")
    json.dump({"table": table, "no_draw": [t["pattern"] for t in no_draw], "fill_fail": fill_fail, "draw_fail": draw_fail,
               "filled": filled, "seeds": args.seeds, "n_templates": len(rows), "n_shapes": len(shapes),
               "n_shapes_once": sum(1 for c in shapes.values() if c == 1), "n_patterns": len(pats),
               "n_callables": len(set().union(*map(set, pats))),
               "python_keys": sum(1 for v in fam.blocks.values() if "python" in v)},
              open(OUT / "inventory.json", "w"), ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
