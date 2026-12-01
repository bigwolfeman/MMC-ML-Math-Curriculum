"""Draft the ```lane blocks of a family file from its records (STYLE.md §8.4).

For every (stage, lane) with records, this prints a proposed lane block:

* Python: the program with each question number replaced by `#qN` when every
  record puts the N-th question number there, else by `#k` (same value, same
  k); other literals stay as lane constants. Operators become `@k` only when
  the records differ in them. Records that still differ give `====`
  alternatives, which the writer must justify (§8.4.2) or remove.
* Lean: the signature line with each hole occurrence in the statement
  replaced by `?k`, and question numbers by `#k`. Verdict records give one
  `verdict:` line per label. A value lane gets a `hole-type:` guess and a
  uniqueness proof chosen by the statement's pinning form (§5.4). Both are
  drafts: the lint run on the 3070 decides whether the proof checks.

The output is a draft for the writer, not a standard: read every line, then
paste the blocks into §5 of the family file above the lane's first record and
run lint_records.py.

    ./.venv/bin/python scripts/trace_design/lane_bootstrap.py docs/.../band-13-inequalities/inequality-strategy.md
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import lanes as LN  # noqa: E402
import lint_records as L  # noqa: E402

_NUM = re.compile(r"(?:(?<=[\[(])|(?<=[^\w)\]\s] )|(?<=^))-?(?<![\w.₀-₉'#?$@])\d+(?:\.\d+)?(?![\w₀-₉])|(?<![\w.₀-₉'#?$@-])\d+(?:\.\d+)?(?![\w₀-₉])")
_PY_OPS = re.compile(r"(?<=\s)(\*\*|//|[-+*/%])(?=\s)")


def _positions(text: str, protect: list) -> list:
    return [m for m in _NUM.finditer(text) if not any(a <= m.start() < b for a, b in protect)]


def _generalize(texts: list, qtexts: list, protects: list) -> list:
    """One template per skeleton: a literal position that is equal in every
    record of the skeleton stays fixed (a lane constant); a position that
    varies becomes a slot, `#qN` when it is always the N-th question number,
    else `#k` numbered left to right. A lane with one record keeps a literal
    fixed unless the question states it."""
    groups: dict = {}
    for text, q, prot in zip(texts, qtexts, protects):
        pos = _positions(text, prot)
        skel = text
        for m in reversed(pos):
            skel = skel[: m.start()] + "\x01" + skel[m.end():]
        groups.setdefault(skel, []).append(([m.group(0) for m in pos], LN.question_numbers(q)))
    out = []
    for skel, rows in groups.items():
        n = len(rows[0][0])
        fills, k = [], 0
        for i in range(n):
            vals = [r[0][i] for r in rows]
            inq = [any(x.merged == LN._norm(v.lstrip("-")) for x in qn) for v, (_, qn) in zip(vals, rows)]
            if len(set(vals)) == 1 and (len(rows) > 1 or not inq[0]):
                fills.append(vals[0])
                continue
            qidx = set()
            for v, (_, qn) in zip(vals, rows):
                idx = [j + 1 for j, x in enumerate(qn) if x.merged == LN._norm(v.lstrip("-"))]
                qidx.add(idx[0] if len(idx) == 1 else None)
            if len(qidx) == 1 and None not in qidx:
                fills.append(f"#q{qidx.pop()}")
            else:
                k += 1
                fills.append(f"#{k}")
        tmpl = skel
        for f in fills:
            tmpl = tmpl.replace("\x01", f, 1)
        out.append(tmpl)
    return sorted(set(out))


def python_lane(recs: list) -> str:
    tmpls = _generalize([r.body for r in recs], [r.qtext for r in recs], [[] for _ in recs])
    if len(tmpls) > 1:
        ops = sorted({_PY_OPS.sub("@1", t) for t in tmpls})
        if len(ops) == 1:
            return ops[0]
    return "\n====\n".join(tmpls)


def _hole_spans(sig: str, holes: list) -> list:
    binders, stmt = LN.split_signature(sig)
    start = len(sig) - len(" := by") - len(stmt)
    spans = []
    for k, h in enumerate(holes, 1):
        for m in re.finditer(r"(?<![\w.])" + re.escape(h) + r"(?![\w])", stmt):
            spans.append((start + m.start(), start + m.end(), k))
    return spans


def lean_templates(recs: list) -> list:
    texts, protects = [], []
    for r in recs:
        si, sig = L.lean_signature(r.body)
        holes = [h.strip() for h in r.header.get("hole", "").split(" ; ") if h.strip()] if r.header.get("kind") == "value" else []
        out = sig
        for a, b, k in sorted(_hole_spans(sig, holes), key=lambda x: -x[0]):
            out = out[:a] + f"?{k}" + out[b:]
        texts.append(out)
        protects.append([(m.start(), m.end()) for m in re.finditer(r"\?\d+", out)])
    return _generalize(texts, [r.qtext for r in recs], protects)


def guess_hole_type(sig: str) -> str:
    for t in ("ℝ", "ℚ", "ℤ"):
        if f": {t}" in sig or f"{t} |" in sig or f"({t})" in sig:
            return t
    return "ℕ"


def guess_proof(sig: str) -> str:
    _, stmt = LN.split_signature(sig)
    if re.match(r"^Is(Least|Greatest|LUB|GLB) ", stmt):
        return "  intro v1 h\n  exact h.unique t"
    if stmt.startswith("Filter.Tendsto"):
        return "  intro v1 h\n  exact tendsto_nhds_unique h t"
    if " ∧ " in stmt and re.search(r"= \?1$", stmt):
        return "  intro v1 h\n  exact h.2.symm.trans t.2"
    if re.search(r"= \?1$", stmt):
        return "  intro v1 h\n  exact h.symm.trans t"
    return "  intro v1 h\n  exact (h.symm.trans t)"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    args = ap.parse_args()
    rep = L.Report()
    path = Path(args.file).resolve()
    records, _, _, existing = L.collect(path, rep)
    have = {k for ln in existing for k in ln.keys}
    sampler = L.Sampler()
    bank = L.parse_phrases()
    by: dict = {}
    for r in records:
        m = L.RECORD_RE.match(r.raw)
        if not m:
            continue
        r.question, r.tool, r.body, r.guess = m.group("q"), m.group("tool"), m.group("body"), m.group("guess")
        seed = int(r.header["seed"])
        if r.header["source"] == "sampler":
            r.qtext = sampler.draw(r.header["stage"], seed, r.header.get("lane"))["question"]  # keyed (stage, lane, seed): STYLE §6.5
        else:
            r.qtext = L.strip_phrase(r.question, seed, r.tool, bank, dual=L.repo_lane_is_dual(r.header["stage"], r.header["lane"])) or r.question
        by.setdefault((r.header["stage"], r.header["lane"]), []).append(r)
    for key, recs in by.items():
        if key in have:
            continue
        tool = recs[0].tool
        head = [f"stage: {key[0]}", f"lane: {key[1]}", f"tool: {tool}"]
        body = ""
        if tool == "python":
            body = python_lane(recs)
        else:
            kinds = {r.header.get("kind") for r in recs}
            kinds = {"verdict" if k == "polarity" else k for k in kinds}
            kind = "value verdict" if kinds == {"value", "verdict"} else ("verdict" if "verdict" in kinds else kinds.pop())
            head.append(f"kind: {kind}")
            if kind == "verdict":
                table: dict = {}
                for r in recs:
                    table.setdefault(r.guess, []).append(r)
                for label, rs in sorted(table.items()):
                    for t in lean_templates(rs):
                        head.append(f"verdict: {label} => {t}")
            else:
                tmpls = lean_templates(recs)
                head += [f"signature: {t}" for t in tmpls]
                if kind == "value":
                    n = len([h for h in recs[0].header.get("hole", "").split(" ; ") if h.strip()])
                    _, sig = L.lean_signature(recs[0].body)
                    head.append("hole-type: " + " ; ".join([guess_hole_type(sig)] * n))
                    body = guess_proof(tmpls[0]) if n == 1 else "  intro " + " ".join(f"v{k}" for k in range(1, n + 1)) + " h\n  exact ⟨h.symm.trans t, rfl⟩"
            hints = sorted({c for r in recs for _, c in L._hint_lists(r.body)})
            if hints:
                head.append("hints: " + re.sub(r"(?<=[-+] )\d+(?:\s*/\s*\d+)?", "$1", hints[0]).replace("- $1", "± $1").replace("+ $1", "± $1"))
        block = "\n".join(head) + ("\n---\n" + body if body else "")
        print(f"```lane\n{block}\n```\n")
    sampler.release()


if __name__ == "__main__":
    main()
