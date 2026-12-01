"""Migrate family files from STYLE.md v2.1 to v2.2 (S22, 2026-09-26).

v2.2 moves the last per-record facts into the lane block, so the block alone
emits every record (STYLE.md §8.4.3-§8.4.5, §12.2):

* `type:` / `read:` (P-C): from the records' headers, one type per outcome.
  Record headers lose `type:`, `read:` and `hole:`; holes are derived from
  the guess (`lane_spec.derive_holes`). A template whose records wrote a
  parenthesized hole (`(-7)`) takes the argument slot `?(k)`.
* `bind:` (P-A): the question position of every slot. Each record's own
  binding is read by matching its body (or signature) and locating each slot
  text in its question. Over the coverage draws, Python bindings are checked
  by running the filled program, Lean bindings by filling and grounding the
  statement (the linter's L86 probe kernel-checks one draw per question
  template afterwards). A decision list of `search(...)` predicates over the
  question separates draws that need different bindings.
* `proof:` (P-B): each record's tactic lines, with numbers that are a hole or
  a slot of the record written as `?k` / `#k`, per outcome and surface.
* `hints:` is retired (the proof lines carry the hint lists).

The script rewrites the files in place (or prints a report with `--check`)
and lists what it could not decide under `UNRESOLVED`, for a hand fix. It
never edits a record's question, body, guess or token count.

    ./.venv/bin/python scripts/trace_design/migrate_v22.py [FILE ...] --draws /tmp/claude-1000/s22/draws.jsonl [--check]
"""
from __future__ import annotations

import argparse
import collections
import itertools
import json
import os
import re
import sys
import time
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(HERE))

import lanes as LN  # noqa: E402
from canon_printer import canonical_python  # noqa: E402
from olympiad_data.tool_records import comparator as C  # noqa: E402
from olympiad_data.tool_records import family as F  # noqa: E402

FENCE = re.compile(r"^(`{3,})(.*)$")
NUM_TOKEN = re.compile(r"(?<![\w.#?$₀-₉'])-?\d+(?:\.\d+)?(?![\w₀-₉])")
TYPE_JOIN = {frozenset({"int", "expr"}): "expr", frozenset({"int", "rational"}): "rational",
             frozenset({"rational", "expr"}): "expr", frozenset({"int", "rational", "expr"}): "expr"}


# ---------------------------------------------------------------- file model

@dataclass
class Span:
    start: int  # index of the opening fence line
    end: int  # index of the closing fence line
    info: str
    lines: list  # the lines between the fences


def spans(lines: list) -> list:
    out, i = [], 0
    while i < len(lines):
        m = FENCE.match(lines[i])
        if not m:
            i += 1
            continue
        ticks, info = m.group(1), m.group(2).strip()
        j = i + 1
        while j < len(lines) and lines[j] != ticks:
            j += 1
        out.append(Span(i, j, info, lines[i + 1:j]))
        i = j + 1
    return out


@dataclass
class Rec:
    span: Span
    path: Path
    header: dict
    raw: str
    question: str
    tool: str
    body: str
    guess: str
    qtext: str = ""
    opts: list = field(default_factory=list)  # [(index alt|surface, canonical map)] this record's bindings
    outcome: str = ""
    holes: list = field(default_factory=list)

    @property
    def key(self):
        return (self.header["stage"], self.header["lane"])


def parse_rec(sp: Span, path: Path, bank: dict) -> Rec | None:
    text = "\n".join(sp.lines)
    header, raw = {}, ""
    for i, ln in enumerate(sp.lines):
        if ln == "---":
            raw = "\n".join(sp.lines[i + 1:])
            break
        k, v = ln.split(":", 1)
        header[k.strip()] = v.strip()
    m = F.RECORD_RE.match(raw)
    if not m:
        print(f"WARN {path}:{sp.start + 1}: record does not parse", file=sys.stderr)
        return None
    r = Rec(sp, path, header, raw, m.group("q"), m.group("tool"), m.group("body"), m.group("guess"))
    r.qtext = F.strip_phrase(r.question, int(header["seed"]), r.tool, bank) or r.question
    del text
    return r


# ---------------------------------------------------------------- bindings of one record

def _slot_names_in_order(template: str) -> list:
    out = []
    for m in LN._SLOT.finditer(template):
        g = m.groupdict()
        name = None
        if g["num"] or g["arg"]:
            name = f"#{g['num'] or g['arg']}"
        elif g["run"]:
            name = f"##{g['run']}"
        elif g["op"]:
            name = f"@{g['op']}"
        elif g["qn"]:
            name = f"#q{g['qn']}"
        if name and name not in out:
            out.append(name)
    return out


def _preceded_by_minus(template: str, name: str) -> bool:
    pat = re.escape(name) if not name.startswith("#") or name.startswith("##") or name.startswith("#q") else rf"#\(?{name[1:]}\)?"
    return any(template[max(0, m.start() - 1):m.start()] in {"-", "−"} for m in re.finditer(pat + r"(?!\d)", template))


def ref_candidates(name: str, text: str, atoms: LN.QuestionAtoms) -> list:
    if name.startswith("@"):
        return [f"o{i}" for i in range(1, len(atoms.ops) + 1) if atoms.ops[i - 1] == text]
    if name.startswith("##"):
        out = []
        n = len(atoms.nums)
        for a in range(1, n + 1):
            for b in range(a, n + 1):
                for k in "qs":
                    ref = f"{k}{a}..{k}{b}" if b < n else f"{k}{a}.."
                    if atoms.value(ref) == text:
                        out.append(ref)
        return out
    out = []
    if name.startswith("#q"):
        n = int(name[2:])
        return [r for r in (f"s{n}", f"q{n}") if atoms.value(r) == text]
    for n in range(1, len(atoms.nums) + 1):
        for r in (f"s{n}", f"q{n}"):
            if atoms.value(r) == text and r not in out:
                out.append(r)
        for i in range(1, len(atoms.nums[n - 1].parts) + 1 if len(atoms.nums[n - 1].parts) > 1 else 1):
            r = f"q{n}.{i}"
            if atoms.value(r) == text:
                out.append(r)
    return out


def canonical_map(template: str, m: dict, atoms: LN.QuestionAtoms) -> tuple:
    """A record map, sign-canonical: a number slot reads sN (the number with
    its sign) unless the template writes the sign itself; `#qN=sN` is the
    default and is dropped. qN and sN are the same text on an unsigned number,
    so a map read off an unsigned record is rewritten to sN."""
    out = {}
    for k, ref in m.items():
        if re.fullmatch(r"q\d+", ref):
            n = int(ref[1:])
            if not atoms.signed[n - 1] and not _preceded_by_minus(template, k):
                ref = f"s{n}"
        if re.fullmatch(r"q\d+\.\.(?:q?\d+)?", ref):
            nums = [int(x) for x in re.findall(r"\d+", ref)]
            if not any(atoms.signed[i - 1] for i in range(nums[0], (nums[1] if len(nums) > 1 else len(atoms.nums)) + 1)):
                ref = ref.replace("q", "s")
        if k.startswith("#q") and ref == f"s{k[2:]}":
            continue
        out[k] = ref
    return tuple(sorted(out.items()))


def record_options(template: str, text: str, holes: list, atoms: LN.QuestionAtoms, qnums: list, q: str) -> list:
    """Every canonical binding under which `template` fills to `text`."""
    try:
        m = LN.match_template(template, text, holes, qnums)
    except LN.TemplateError:
        return []
    if m is None:
        return []
    names = [n for n in _slot_names_in_order(template)]
    texts = dict(m.slots)
    choices = []
    for n in names:
        if n.startswith("#q"):
            # the matched text of #qN is not recorded by the matcher: read it off the fill
            choices.append([f"s{n[2:]}", f"q{n[2:]}"])
            continue
        t = texts.get(n)
        if t is None:
            return []
        c = ref_candidates(n, t, atoms)
        if not c:
            return []
        choices.append(c)
    out = []
    for combo in itertools.islice(itertools.product(*choices), 5000):
        mp = dict(zip(names, combo))
        b = LN.BindLine("", None, mp)
        try:
            if LN.Filler(b, atoms, holes).fill(template) != text:
                continue
        except LN.FillError:
            continue
        cm = canonical_map(template, mp, atoms)
        if cm not in out:
            out.append(cm)
    return out


# ---------------------------------------------------------------- draws

def load_draws(path: Path) -> dict:
    by = collections.defaultdict(list)
    with open(path) as f:
        for line in f:
            d = json.loads(line)
            if "error" not in d:
                by[d["stage"]].append(d)
    return by


def coverage_rows(all_files: list) -> dict:
    rows = {}
    for p in all_files:
        for b in F.fenced_blocks(p):
            if b.info == "coverage":
                for r in F.parse_coverage(b):
                    rows[(r.stage, r.lane)] = r
    return rows


# ---------------------------------------------------------------- predicates

WORD = re.compile(r"[A-Za-z][A-Za-z'-]*")


def atoms_of(q: str) -> set:
    """Literal fragments of a question a `search(...)` predicate may test:
    runs of 1-4 words joined exactly as in the question, and `^Word`."""
    out = set()
    words = [(m.start(), m.end()) for m in WORD.finditer(q)]
    for i in range(len(words)):
        for j in range(i, min(i + 4, len(words))):
            frag = q[words[i][0]:words[j][1]]
            if re.fullmatch(r"[A-Za-z' -]+", frag) and len(frag) >= 3:
                out.add(frag)
    if words:
        out.add("^" + q[words[0][0]:words[0][1]])
    return out


def atom_holds(atom: str, q: str) -> bool:
    return q.startswith(atom[1:]) if atom.startswith("^") else atom in q


def decision_list(items: list, candidates: list, tkeys: list | None = None) -> tuple:
    """items: [(question, ok set of candidate indices)]. Returns
    ([(atom or None, candidate index)], unresolved questions). First match
    wins; the last line is the default, the candidate right on the most items
    still pending. Bitsets over the items keep the atom search linear."""
    tkeys = tkeys or [None] * len(items)
    live = [(q, frozenset(ok), tk) for (q, ok), tk in zip(items, tkeys) if ok]
    dead = [q for q, ok in items if not ok]
    n = len(live)
    atom_bits: dict = {}
    for i, (q, _, _) in enumerate(live):
        for a in atoms_of(q):
            atom_bits[a] = atom_bits.get(a, 0) | (1 << i)
    # an atom must be a property of the question template, not of one spin:
    # constant over every sampled draw of a template key (records without a key are their own key)
    by_key: dict = {}
    for i, (_, _, tk) in enumerate(live):
        by_key.setdefault(tk if tk is not None else ("rec", i), 0)
        by_key[tk if tk is not None else ("rec", i)] |= 1 << i
    def consistent(bits: int) -> bool:
        return all((bits & kb) in (0, kb) for kb in by_key.values())
    atom_bits = {a: b for a, b in atom_bits.items() if consistent(b)}
    cand_bits: dict = {}
    for i, (_, ok, _) in enumerate(live):
        for c in ok:
            cand_bits[c] = cand_bits.get(c, 0) | (1 << i)
    pending = (1 << n) - 1
    lines = []
    atoms_sorted = sorted(atom_bits, key=lambda a: (len(a), a))
    while pending:
        cover = {c: bin(b & pending).count("1") for c, b in cand_bits.items()}
        best = max(sorted(cover), key=lambda c: cover[c])
        total = bin(pending).count("1")
        if cover[best] == total:
            lines.append((None, best))
            return lines, dead
        exc = pending & ~cand_bits[best]
        pick = None
        for a in atoms_sorted:
            sel = atom_bits[a] & pending
            if not sel or not (sel & exc):
                continue
            for c, cb in cand_bits.items():
                if sel & ~cb:
                    continue
                words = len(a.split())
                score = (bin(sel & exc).count("1"), min(words, 2), bin(sel).count("1"), -len(a), -c)
                if pick is None or score > pick[0]:
                    pick = (score, a, c, sel)
        if pick is None:
            rest = [live[i][0] for i in range(n) if exc >> i & 1]
            lines.append((None, best))
            return lines, dead + rest
        _, a, c, sel = pick
        lines.append((a, c))
        pending &= ~sel
    return lines, dead


def predicate_text(atom: str) -> str:
    if atom.startswith("^"):
        return f"search('^{atom[1:]}', q)"
    return f"search('{atom}', q)"


# ---------------------------------------------------------------- proofs

def generalize_proofs(group: list, blk_slots) -> tuple:
    """group: [(lines, slot values {name: text}, holes)] of one outcome and
    surface. Returns (template lines, unresolved notes)."""
    notes = []
    skel = None
    token_rows = []
    for lines, slots, holes in group:
        text = "\n".join(lines)
        toks = NUM_TOKEN.split(text)
        nums = NUM_TOKEN.findall(text)
        if skel is None:
            skel = toks
        elif toks != skel:
            notes.append("records of one outcome differ beyond their numbers: the proof text is not one per lane (§5.5)")
            return lines if not group else group[0][0], notes
        token_rows.append((nums, slots, holes))
    out_nums = []
    for pos in range(len(token_rows[0][0])):
        vals = [row[0][pos] for row in token_rows]
        cands = None
        for nums, slots, holes in token_rows:
            v = nums[pos]
            here = set()
            for k, h in enumerate(holes, 1):
                if h == v:
                    here.add(f"?{k}")
            for name, t in slots.items():
                if t == v and (name.startswith("#") and not name.startswith("##")):
                    here.add(name)
            cands = here if cands is None else cands & here
        same = len(set(vals)) == 1
        small = same and vals[0].lstrip("-") in {"0", "1", "2"}
        if same and (len(token_rows) == 1 or not cands) and (small or not cands):
            out_nums.append(vals[0])
            continue
        if cands:
            pref = sorted(cands, key=lambda x: (not x.startswith("?"), x.startswith("#q"), x))
            out_nums.append(pref[0])
            continue
        if same:
            out_nums.append(vals[0])
            continue
        notes.append(f"number position {pos} takes the values {vals}, which no slot or hole of the records explains: a computed slot `{{= ...}}` is needed")
        out_nums.append(vals[0])
    text = ""
    for i, t in enumerate(skel):
        text += t
        if i < len(out_nums):
            text += out_nums[i]
    return text.split("\n"), notes


# ---------------------------------------------------------------- one lane block

@dataclass
class BlockReport:
    where: str
    notes: list = field(default_factory=list)


def migrate_block(lane: LN.Lane, lines: list, recs: list, draws: list, rows: dict, executor, where: str) -> tuple:
    rep = BlockReport(where)
    tool = lane.get("tool")
    table = {C.fold_dashes(k).strip(): k for k in lane.verdicts()}
    # ---- A. typing
    val_recs, lab_recs = [], []
    for r in recs:
        g = C.fold_dashes(r.guess).strip()
        if tool == "lean" and g in table:
            r.outcome = table[g]
            lab_recs.append(r)
        else:
            val_recs.append(r)
    type_lines = []
    read_lines = []
    header_typed = any(r.header.get("type") or r.header.get("read") for r in val_recs)
    if val_recs and not header_typed:
        # records carry no typing (a file already typed at the lane level): keep
        # the block's own `type:`/`read:` lines; never write `type: None`
        type_lines, read_lines = list(lane.list("type")), list(lane.list("read"))
        if not type_lines:
            rep.notes.append("UNRESOLVED typing: neither the records nor the block declare a type")
        for r in val_recs:
            r.outcome = LN.CLAIM_OUTCOME if "claim" in lane.kinds() else LN.VALUE_OUTCOME
    elif val_recs:
        pairs = collections.Counter((r.header.get("type"), r.header.get("read")) for r in val_recs)
        if tool == "python" and len({t for t, _ in pairs}) > 1 and "label" in {t for t, _ in pairs}:
            labels = sorted({C.fold_dashes(r.guess).strip() for r in val_recs if r.header.get("type") == "label"})
            rest = {(t, rd) for (t, rd) in pairs if t != "label"}
            if len(rest) == 1:
                t, rd = next(iter(rest))
                type_lines.append(t)
                read_lines = [rd] if rd else []
                type_lines += [f"{lb} => label" for lb in labels]
            else:
                rep.notes.append(f"UNRESOLVED typing: {dict(pairs)}")
        else:
            types = {t for t, _ in pairs}
            reads = {rd for _, rd in pairs}
            # a read without `$k` is a label read (v2.2); several reads are fine when at most one has captures
            real = sorted({rd for rd in reads if rd})
            capt = [rd for rd in real if re.search(r"\$\d", rd.split(" => ", 1)[0])]
            label_reads = [rd for rd in real if rd not in capt]
            types_wo_label = {t for t, rd in pairs if rd not in label_reads} or types
            t = next(iter(types_wo_label)) if len(types_wo_label) == 1 else TYPE_JOIN.get(frozenset(types_wo_label))
            if t is None or len(capt) > 1:
                rep.notes.append(f"UNRESOLVED typing: {dict(pairs)} (several capture reads: pattern outcomes, STYLE §5.3)")
                t = t or pairs.most_common(1)[0][0][0]
            elif len(types) > 1:
                rep.notes.append(f"typing: records wrote {sorted(types, key=str)}; the block types the value outcome `{t}`")
            type_lines.append(t)
            read_lines = label_reads + capt
        for r in val_recs:
            r.outcome = LN.CLAIM_OUTCOME if "claim" in lane.kinds() else LN.VALUE_OUTCOME
    for r in lab_recs:
        if r.header.get("type") not in (None, "label"):
            rep.notes.append(f"UNRESOLVED: verdict record seed {r.header['seed']} has type {r.header.get('type')}")
    # a block rebuilt with its typing, for hole derivation
    new_header = [ln for ln in lines[:lines.index("---")] if ln.split(":", 1)[0].strip() not in {"hints", "type", "read", "bind", "proof"}] if "---" in lines else [ln for ln in lines if ln.split(":", 1)[0].strip() not in {"hints", "type", "read", "bind", "proof"}]
    body_lines = lines[lines.index("---") + 1:] if "---" in lines else []
    typed = LN.parse_lane(lane.path, lane.line, "\n".join([*new_header, *(f"type: {t}" for t in type_lines), *(f"read: {rd}" for rd in read_lines), "---", *body_lines]))
    # ---- B. holes and argument slots
    sig_fix: dict = {}  # template text -> set of hole indices written with parentheses
    for r in val_recs:
        if tool != "lean" or r.outcome != LN.VALUE_OUTCOME:
            continue
        want = [h.strip() for h in r.header.get("hole", "").split(" ; ") if h.strip()]
        try:
            got = LN.derive_holes(typed, r.guess)
        except LN.FillError as exc:
            rep.notes.append(f"UNRESOLVED holes, seed {r.header['seed']}: {exc}")
            got = want
        r.holes = got
        bare = [re.sub(r"^\((.*)\)$", r"\1", h) if not h.startswith("((") else h for h in want]
        if got != want and got != bare:
            rep.notes.append(f"UNRESOLVED hole spelling, seed {r.header['seed']}: the record writes {want}, the derived holes are {got}")
            continue
        sig = next(ln for ln in r.body.split("\n") if ln.startswith("theorem "))
        for tmpl in typed.list("signature"):
            if LN.match_template(tmpl, sig, want, LN.question_numbers(r.qtext)):
                for k, (w_, b_) in enumerate(zip(want, bare), 1):
                    if w_ != b_:
                        sig_fix.setdefault(tmpl, set()).add(k)
                break
    fixed_sigs = {}
    for tmpl, ks in sig_fix.items():
        new = tmpl
        for k in ks:
            new = re.sub(rf"(?<!\()\?{k}(?!\d)", f"?({k})", new)
        fixed_sigs[tmpl] = new
    if fixed_sigs:
        new_header = [f"signature: {fixed_sigs.get(ln[len('signature: '):], ln[len('signature: '):])}" if ln.startswith("signature: ") else ln for ln in new_header]
        typed = LN.parse_lane(lane.path, lane.line, "\n".join([*new_header, *(f"type: {t}" for t in type_lines), *(f"read: {rd}" for rd in read_lines), "---", *body_lines]))
        rep.notes.append(f"argument hole slots: {len(fixed_sigs)} template(s) take `?(k)`")
    # ---- C. bindings
    candidates: list = []  # [(index, canonical map)]
    for r in recs:
        atoms = LN.QuestionAtoms.of(r.qtext)
        qn = LN.question_numbers(r.qtext)
        opts = []
        if tool == "python":
            for i, t in enumerate(LN.python_templates(typed.body)):
                opts += [(i, m) for m in record_options(t, r.body, [], atoms, qn, r.qtext)]
        else:
            sig = next(ln for ln in r.body.split("\n") if ln.startswith("theorem "))
            holes = r.holes if r.outcome == LN.VALUE_OUTCOME else []
            tmpls = typed.list("signature") if r.outcome in (LN.VALUE_OUTCOME, LN.CLAIM_OUTCOME) else typed.verdicts().get(r.outcome, [])
            n_s = LN.surfaces(typed)
            for i, t in enumerate(tmpls):
                surf_ids = [i] if len(tmpls) > 1 else list(range(n_s))
                for m in record_options(t, sig, holes, atoms, qn, r.qtext):
                    opts += [(si, m) for si in surf_ids]
        r.opts = opts
        if not opts:
            rep.notes.append(f"UNRESOLVED binding: record seed {r.header['seed']} ({r.header['source']}) fits no template with a question-position binding")
        for o in opts:
            if o not in candidates:
                candidates.append(o)
    # merge candidates that differ only in slots other templates do not use: keep as is (few)
    items, tkeys = [], []  # (question, ok candidate ids), template key of each
    for r in recs:
        items.append((r.qtext, {candidates.index(o) for o in r.opts}))
        tkeys.append(rec_template(r) if r.header.get("source") == "sampler" else None)
    record_lanes = {ln for ln in typed.lanes if rows.get((typed.get("stage"), ln)) and rows[(typed.get("stage"), ln)].status == "record"}
    preds = [(LN.compile_predicate(p), p) for key in ("exclude", "degenerate") for p in typed.list(key)]
    stage = typed.get("stage")
    probe_draws = []
    for d in draws:
        if d["lane"] not in record_lanes:
            continue
        try:
            if any(fn(d["question"], d["answer"]) for fn, _ in preds):
                continue
        except Exception:
            continue
        probe_draws.append(d)
    if candidates and probe_draws:
        t0 = time.monotonic()
        ok_sets = draw_ok_sets(typed, candidates, probe_draws, executor, recs, rep)
        print(f"    draws: {len(probe_draws)}, candidates: {len(candidates)}, {time.monotonic() - t0:.1f} s", file=sys.stderr, flush=True)
        if tool == "python" and any(not ok for ok in ok_sets):
            t0 = time.monotonic()
            extra = python_fallback(typed, candidates, probe_draws, ok_sets, executor)
            print(f"    fallback: {len(extra)} binding(s), {time.monotonic() - t0:.1f} s", file=sys.stderr, flush=True)
            if extra:
                candidates += extra
                ok_sets = draw_ok_sets(typed, candidates, probe_draws, executor, recs, rep)
                rep.notes.append(f"binding: {len(extra)} binding(s) found by search for question templates no record covers (question-order tie-break)")
        items += [(d["question"], ok) for d, ok in zip(probe_draws, ok_sets)]
        tkeys += [LN.template_key(d["template"]) for d in probe_draws]
    bind_lines = []
    if candidates:
        dl, dead = decision_list(items, list(range(len(candidates))), tkeys)
        if dead:
            rep.notes.append(f"UNRESOLVED binding: {len(dead)} question(s) that no record binding fits, e.g. {dead[0][:120]!r}")
        n_alt = len(LN.python_templates(typed.body)) if tool == "python" else 1
        n_surf = LN.surfaces(typed) if tool == "lean" else 1
        for atom, c in dl:
            idx, mp = candidates[c]
            toks = [f"{k}={v}" for k, v in mp]
            if tool == "python" and n_alt > 1:
                toks.append(f"alt={idx + 1}")
            if tool == "lean" and n_surf > 1:
                toks.append(f"surface={idx + 1}")
            if not toks:
                toks = []
            text = " ".join(toks)
            bind_lines.append(f"{predicate_text(atom)} => {text}" if atom else text)
        if len(bind_lines) == 1 and not bind_lines[0]:
            bind_lines = []
        # a default line with nothing to say is dropped only when the block has nothing to bind
        bind_lines = [b if b else "" for b in bind_lines]
    # ---- D. proofs
    proof_lines = []
    if tool == "lean":
        groups = collections.defaultdict(list)
        for r in recs:
            if not r.opts:
                continue
            surf, mp = r.opts[0]
            b = LN.BindLine("", None, dict(mp), 0, surf)
            atoms = LN.QuestionAtoms.of(r.qtext)
            fl = LN.Filler(b, atoms, r.holes if r.outcome in (LN.VALUE_OUTCOME, LN.CLAIM_OUTCOME) else [])
            slots = {}
            for t in _all_slot_names(typed):
                try:
                    slots[t] = fl.slot(t)
                except LN.FillError:
                    pass
            blines = r.body.split("\n")
            si = next(i for i, ln in enumerate(blines) if ln.startswith("theorem "))
            tac = [ln[2:] for ln in blines[si + 1:]]
            groups[(r.outcome, surf)].append((tac, slots, r.holes if r.outcome == LN.VALUE_OUTCOME else []))
        n_surf = LN.surfaces(typed)
        outcomes = sorted({oc for oc, _ in groups}, key=lambda x: (x not in (LN.VALUE_OUTCOME, LN.CLAIM_OUTCOME), x))
        for oc in outcomes:
            per = {}
            for s in range(n_surf):
                if (oc, s) in groups:
                    t, notes = generalize_proofs(groups[(oc, s)], None)
                    per[s] = t
                    rep.notes += [f"UNRESOLVED proof {oc} surface {s + 1}: {n}" for n in notes]
            texts = {tuple(v) for v in per.values()}
            if not per:
                rep.notes.append(f"UNRESOLVED proof {oc}: its records match no surface of the block ({n_surf} surface(s))")
            elif len(texts) == 1:
                # one text for every surface that has a record: it serves all surfaces
                if len(per) < n_surf:
                    rep.notes.append(f"proof {oc}: surfaces {sorted(set(range(1, n_surf + 1)) - {s + 1 for s in per})} have no record; the one text serves them (L86 probes check it)")
                for ln in next(iter(texts)):
                    proof_lines.append(f"{oc} => {ln}")
            else:
                for s in range(n_surf):
                    src = per.get(s)
                    if src is None:
                        rep.notes.append(f"UNRESOLVED proof {oc}: no record of surface {s + 1}; its lines are copied from surface {min(per) + 1}")
                        src = per[min(per)]
                    for ln in src:
                        proof_lines.append(f"{oc}#{s + 1} => {ln}")
        missing = [oc for oc in ([LN.VALUE_OUTCOME] if typed.list("signature") and "claim" not in typed.kinds() else []) + ([LN.CLAIM_OUTCOME] if "claim" in typed.kinds() else []) + list(typed.verdicts()) if oc not in outcomes]
        for oc in missing:
            rep.notes.append(f"UNRESOLVED proof: outcome {oc!r} has no record, so no proof lines")
    # ---- E. assemble
    head = []
    inserted_type = inserted_bind = inserted_proof = False
    keys_order = [ln.split(":", 1)[0].strip() for ln in new_header]
    last_template = max((i for i, k in enumerate(keys_order) if k in {"signature", "verdict"}), default=None)
    for i, ln in enumerate(new_header):
        k = ln.split(":", 1)[0].strip()
        if k in {"signature", "verdict"} and not inserted_bind:
            head += [f"bind: {b}" if b else "bind:" for b in bind_lines if b is not None and b != ""]
            inserted_bind = True
        head.append(ln)
        if k == ("kind" if tool == "lean" and "kind" in keys_order else "tool") and not inserted_type:
            head += [f"type: {t}" for t in type_lines] + [f"read: {rd}" for rd in read_lines]
            if tool == "python":
                head += [f"bind: {b}" for b in bind_lines if b]
                inserted_bind = True
            inserted_type = True
        if last_template is not None and i == last_template and not inserted_proof:
            head += [f"proof: {p}" for p in proof_lines]
            inserted_proof = True
    if not inserted_type:
        head += [f"type: {t}" for t in type_lines] + [f"read: {rd}" for rd in read_lines]
    if tool == "lean" and not inserted_bind:
        head += [f"bind: {b}" for b in bind_lines if b]
    if tool == "lean" and not inserted_proof:
        head += [f"proof: {p}" for p in proof_lines]
    new_lines = head + (["---"] + body_lines if body_lines or "---" in lines else [])
    return new_lines, rep


def _all_slot_names(lane: LN.Lane) -> set:
    names = set()
    texts = lane.list("signature") + [t for ts in lane.verdicts().values() for t in ts] + LN.python_templates(lane.body if lane.get("tool") == "python" else "")
    for t in texts:
        names |= set(_slot_names_in_order(t))
    return {n for n in names}


def is_canonical_program(body: str) -> bool:
    """True when a filled program parses and equals its canonical print. A
    binding that fills a program which does not parse (`2 * x ** 2 = 0` from
    a question's `=`) is wrong on that draw, not an error of the migration."""
    try:
        return canonical_python(body) == body
    except SyntaxError:
        return False


def draw_ok_sets(lane: LN.Lane, candidates: list, draws: list, executor, recs: list, rep: BlockReport) -> list:
    """For each draw, the candidate bindings that are right on it. Python: the
    filled program prints the DSL answer. Lean: the draw's question template
    has a record, and the candidate is that record's binding; else every
    candidate whose fill is grounded (the probe decides later)."""
    tool = lane.get("tool")
    wording = lane.wording()
    out = []
    if tool == "python":
        templates = LN.python_templates(lane.body)
        jobs = {}
        fills = []
        for d in draws:
            atoms = LN.QuestionAtoms.of(d["question"])
            row = {}
            for ci, (alt, mp) in enumerate(candidates):
                try:
                    body = LN.Filler(LN.BindLine("", None, dict(mp), alt, 0), atoms, []).fill(templates[alt])
                except (LN.FillError, IndexError):
                    continue
                if not is_canonical_program(body):
                    continue
                have = set(LN.python_numbers(body))
                if any(x.merged not in wording and not x.found_in(have) for x in LN.question_numbers(d["question"])):
                    continue
                row[ci] = body
                jobs[body] = None
            fills.append(row)
        bodies = sorted(jobs)
        for b, res in zip(bodies, executor.run_many(bodies)):
            jobs[b] = res
        for d, row in zip(draws, fills):
            guess = C.to_render_minus(d["answer"])
            ok = set()
            for ci, body in row.items():
                res = jobs[body]
                if not res.ok:
                    continue
                typ, read = LN.outcome_typing(lane, LN.outcome_of(lane, guess), guess)
                try:
                    if C.same(C.read_guess(guess, typ, read), C.read_stdout(res.out, typ), typ):
                        ok.add(ci)
                except C.ValueError_:
                    pass
            out.append(ok)
        return out
    by_template = collections.defaultdict(set)
    for r in recs:
        if r.header.get("source") != "sampler":
            continue
        tk = rec_template(r)
        if tk is not None:
            by_template[tk] |= {candidates.index(o) for o in r.opts}
    for d in draws:
        tk = LN.template_key(d["template"])
        if tk in by_template and by_template[tk]:
            out.append(set(by_template[tk]))
            continue
        guess = C.to_render_minus(d["answer"])
        ok = set()
        for ci, (surf, mp) in enumerate(candidates):
            b = LN.BindLine("", None, dict(mp), 0, surf)
            try:
                oc = LN.outcome_of(lane, guess)
                holes = LN.derive_holes(lane, guess) if oc in (LN.VALUE_OUTCOME, LN.CLAIM_OUTCOME) else []
                tmpls = LN.outcome_templates(lane, oc)
                t = LN.surface_template(tmpls, surf) if len(tmpls) > 1 else tmpls[0]
                sig = LN.Filler(b, LN.QuestionAtoms.of(d["question"]), holes).fill(t)
            except (LN.FillError, IndexError, KeyError):
                continue
            have = set(LN.statement_numbers(sig))
            if any(x.merged not in wording and not x.found_in(have) for x in LN.question_numbers(d["question"])):
                continue
            ok.add(ci)
        out.append(ok)
    return out


def python_fallback(lane: LN.Lane, candidates: list, draws: list, ok_sets: list, executor) -> list:
    """Bindings for the question templates no record binding fits. For each
    template key with an uncovered draw: every injective map of the program's
    slots to the draw's number and operator references (sN, or qN where the
    template writes the minus; parts qN.i), in question order, kept when the
    filled program prints the DSL answer on every draw of the key. Among
    survivors that differ only by a permutation, the first in question order
    wins (STYLE §4.3: operands keep the question's order)."""
    templates = LN.python_templates(lane.body)
    wording = lane.wording()
    by_key = collections.defaultdict(list)
    for d, ok in zip(draws, ok_sets):
        by_key[LN.template_key(d["template"])].append((d, bool(ok)))
    new = []
    for key, ds in by_key.items():
        if all(ok for _, ok in ds):
            continue
        d0 = next(d for d, ok in ds if not ok)
        atoms = LN.QuestionAtoms.of(d0["question"])
        found = None
        for alt, tmpl in enumerate(templates):
            names = [n for n in _slot_names_in_order(tmpl) if not n.startswith("#q")]
            num_refs = []
            for i in range(1, len(atoms.nums) + 1):
                num_refs.append((f"s{i}", i, None))
                parts = atoms.nums[i - 1].parts
                if len(parts) > 1:
                    num_refs += [(f"q{i}.{j}", i, j) for j in range(1, len(parts) + 1)]
            choices = []
            for nm in names:
                if nm.startswith("@"):
                    choices.append([(f"o{i}", None, None) for i in range(1, len(atoms.ops) + 1)])
                elif nm.startswith("##"):
                    choices.append([])
                else:
                    minus = _preceded_by_minus(tmpl, nm)
                    choices.append([((r.replace("s", "q", 1) if minus and r.startswith("s") else r), n, j) for r, n, j in num_refs])
            if any(not c for c in choices):
                continue
            combos = []
            for combo in itertools.islice(itertools.product(*choices), 20000):
                used = [(n, j) for _, n, j in combo if n is not None]
                if any(a[0] == b[0] and (a[1] is None or b[1] is None or a[1] == b[1]) for a, b in itertools.combinations(used, 2)):
                    continue
                combos.append(tuple(sorted((nm, r) for nm, (r, _, _) in zip(names, combo))))
            # Chunks of 64 combos in product (question) order; within a chunk, staged: the
            # survivors on one draw at a time, one batched run per draw. The first chunk with a
            # survivor decides, so the first binding in question order wins without running all.
            ordered = list(dict.fromkeys(combos))
            alive = []
            for c0 in range(0, len(ordered), 64):
                alive = ordered[c0:c0 + 64]
                for d, _ in ds:
                    if not alive:
                        break
                    at = LN.QuestionAtoms.of(d["question"])
                    guess = C.to_render_minus(d["answer"])
                    typ, read = LN.outcome_typing(lane, LN.outcome_of(lane, guess), guess)
                    try:
                        want = C.read_guess(guess, typ, read)
                    except C.ValueError_:  # the lane's typing cannot read this answer: no binding can be right
                        alive = []
                        break
                    bodies = {}
                    for mp in alive:
                        try:
                            body = LN.Filler(LN.BindLine("", None, dict(mp), alt, 0), at, []).fill(tmpl)
                        except LN.FillError:
                            continue
                        if not is_canonical_program(body):
                            continue
                        have = set(LN.python_numbers(body))
                        if any(x.merged not in wording and not x.found_in(have) for x in LN.question_numbers(d["question"])):
                            continue
                        bodies[mp] = body
                    uniq = sorted(set(bodies.values()))
                    results = dict(zip(uniq, executor.run_many(uniq)))
                    keep = []
                    for mp in alive:
                        res = results.get(bodies.get(mp))
                        if res is None or not res.ok:
                            continue
                        try:
                            if C.same(want, C.read_stdout(res.out, typ), typ):
                                keep.append(mp)
                        except C.ValueError_:
                            continue
                    alive = keep
                if alive:
                    break
            if alive:
                found = (alt, alive[0])
            if found:
                break
        if found and found not in candidates and found not in new:
            new.append(found)
    return new


_TEMPLATE_OF: dict = {}


def rec_template(r: Rec):
    # keyed (stage, lane, seed): two generators of one stage draw at the same seed (STYLE §6.5)
    return _TEMPLATE_OF.get((r.header["stage"], r.header["lane"], int(r.header["seed"])))


# ---------------------------------------------------------------- driver

def migrate_file(path: Path, draws_by: dict, rows: dict, bank: dict, executor, check: bool) -> list:
    lines = path.read_text().split("\n")
    sps = spans(lines)
    recs = []
    for sp in sps:
        if sp.info == "record":
            r = parse_rec(sp, path, bank)
            if r:
                recs.append(r)
    for d_list in draws_by.values():
        for d in d_list:
            _TEMPLATE_OF[(d["stage"], d["lane"], d["seed"])] = LN.template_key(d["template"])
    reports = []
    edits = []  # (start, end, new lines) spans to replace (the lines between the fences)
    for sp in sps:
        if sp.info != "lane":
            continue
        lane = LN.parse_lane(path, sp.start + 1, "\n".join(sp.lines))
        # A self-test fixture's negative records (`expect-fail:` other than `none`) are mutations, never exemplars.
        mine = [r for r in recs if r.key in lane.keys and r.header.get("expect-fail", "none") == "none"]
        draws = draws_by.get(lane.get("stage"), [])
        t0 = time.monotonic()
        new, rep = migrate_block(lane, sp.lines, mine, draws, rows, executor, f"{path.name}:{sp.start + 1} {lane.get('stage')} {lane.get('lane')}")
        print(f"  {lane.get('stage')} {lane.get('lane')[:40]}: {time.monotonic() - t0:.1f} s", file=sys.stderr, flush=True)
        reports.append(rep)
        edits.append((sp.start + 1, sp.end, new))
    for r in recs:
        hdr_end = r.span.lines.index("---")
        kept = [ln for ln in r.span.lines[:hdr_end] if ln.split(":", 1)[0].strip() not in {"type", "read", "hole"}]
        edits.append((r.span.start + 1, r.span.end, kept + r.span.lines[hdr_end:]))
    for a, b, new in sorted(edits, key=lambda e: -e[0]):
        lines[a:b] = new
    if not check:
        path.write_text("\n".join(lines))
    return reports


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--draws", default="/tmp/claude-1000/s22/draws.jsonl")
    ap.add_argument("--check", action="store_true", help="report only; write nothing")
    ap.add_argument("--report", help="write the per-block report here (markdown)")
    args = ap.parse_args()
    from olympiad_data.tool_records.pyexec import PyExecutor

    files = [Path(f).resolve() for f in args.files] or F.family_files()
    bank = F.parse_phrases()
    rows = coverage_rows(F.family_files())
    draws_by = load_draws(Path(args.draws))
    out = []
    n_unres = 0
    # A right binding runs well under 1 s; a slower program is a wrong binding, or its draw is reported UNRESOLVED.
    with PyExecutor(4, timeout=3.0) as ex:
        for p in files:
            reps = migrate_file(p, draws_by, rows, bank, ex, args.check)
            for rp in reps:
                if rp.notes:
                    out.append(f"- {rp.where}")
                    for n in rp.notes:
                        out.append(f"  - {n}")
                        n_unres += n.startswith("UNRESOLVED")
            print(f"{p.name}: {len(reps)} lane blocks", file=sys.stderr)
    text = "\n".join(out)
    if args.report:
        Path(args.report).write_text(text + "\n")
    else:
        print(text)
    print(f"migrate_v22: {len(files)} files, {n_unres} UNRESOLVED notes", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
