"""Proof DRAFTING: the `proof:` lines of a Lean lane block, from its exemplars.

STYLE v2.2 (P-B) puts a Lean record's tactic lines in its lane block as
`proof: <outcome>[#i] => <tactic>`. This module drafts those lines for a block
that has exemplar records but no `proof:` lines yet (a new sibling lane, or a
v2.1 block being migrated). It is not read at admission: the emitter fills
from the block's own `proof:` lines (`lane_spec.fill_lean`). Use it through
`python -m olympiad_data.tool_records.admission proofs --out FILE` and review
the result like code.

Derivation, per (outcome, surface) group of exemplars of one lane block:

1. Each exemplar's signature is matched against its outcome's template (the
   linter's matcher), which gives its slot texts (`#k`) and, for a value
   record, its holes (`?k`, from the `hole:` header).
2. In the first exemplar's tactic text every number, and every text equal to
   a slot or hole value (`-3`, `(-3)`, `{-6}`, `-1 / 3`), is an occurrence.
   The other exemplars are aligned to it by a regex whose fixed parts are the
   text between occurrences; an exemplar that does not align differs in more
   than numbers, and the group cannot be generalized.
3. Each occurrence becomes the slot or hole whose value it equals in EVERY
   exemplar of the group, or stays a literal when it has one text in every
   exemplar. A number that varies across exemplars and equals no slot or hole
   is a value the proof computes (a witness, a bound): the group cannot be
   generalized without P-B's computed slot, and draws of that outcome are
   rejected `no_proof_template`.
4. Ties (a number that equals a slot in every exemplar and never varies) are
   recorded in `ambiguous`: the slot is chosen, except for 0, 1 and 2, which
   stay literal. A wrong choice never admits a wrong record: the kernel check
   of `t` fails on the instances where the two readings differ.
5. The template, refilled from each exemplar's slots and holes, must equal
   that exemplar's tactic lines byte for byte; anything else raises.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from olympiad_data.core.text_norm import fold_dashes
from olympiad_data.tool_records import lane_spec as LS

SMALL_LITERALS = {"0", "1", "2"}
_NUMBER = r"\d+(?:\.\d+)?"


class ProofError(Exception):
    pass


@dataclass
class ProofSet:
    """The record tactic lines of one lane block."""

    block: str
    source: str  # "derived-from-exemplars"
    proofs: dict = field(default_factory=dict)  # (outcome, surface) -> [line]
    failed: dict = field(default_factory=dict)  # (outcome, surface) -> reason
    ambiguous: list = field(default_factory=list)  # [(outcome, surface, text, chosen)]
    exemplars: dict = field(default_factory=dict)  # (outcome, surface) -> [(path, line)]

    def lines(self, outcome: str, surface: int, n_templates: int) -> list:
        key = (outcome, surface if n_templates > 1 else 0)
        if key in self.proofs:
            return self.proofs[key]
        if key in self.failed:
            raise LS.FillError("no_proof_template", f"{self.block} {outcome}#{key[1]}: {self.failed[key]}")
        raise LS.FillError("no_proof_template", f"{self.block} {outcome}#{key[1]}: no exemplar of this outcome and surface")


def exemplar_outcome(lane, header_kind: str, guess: str) -> str:
    if header_kind == "value":
        return LS.VALUE_OUTCOME
    if header_kind == "claim":
        return LS.CLAIM_OUTCOME
    return fold_dashes(guess).strip()


def outcome_templates(lane, outcome: str) -> list:
    if outcome in (LS.VALUE_OUTCOME, LS.CLAIM_OUTCOME):
        return lane.list("signature")
    return {fold_dashes(k).strip(): v for k, v in lane.verdicts().items()}.get(outcome, [])


def split_body(body: str) -> tuple:
    """(signature line, tactic lines) of a record body."""
    lines = body.split("\n")
    for i, ln in enumerate(lines):
        if ln.startswith("theorem t"):
            return ln, lines[i + 1:]
    raise ProofError("the body has no `theorem t` line")


def _options(slots: dict, holes: list) -> dict:
    """text -> [slot or hole names that print as that text]."""
    out: dict = {}
    for name, v in sorted(slots.items(), key=lambda kv: (len(kv[0]), kv[0])):
        if not re.fullmatch(r"#\d+", name):
            continue
        k = name[1:]
        out.setdefault(v, []).append(f"#{k}")
        out.setdefault(LS.paren(v), []).append(f"#({k})")
    for k, h in enumerate(holes, 1):
        out.setdefault(h, []).append(f"?{k}")
        out.setdefault(LS.paren(h), []).append(f"?({k})")
    return out


def _occurrences(text: str, opts: dict) -> list:
    """[(start, end)] of the occurrences in `text`: option texts (longest
    first) and every number, at word boundaries, left to right."""
    alts = sorted(opts, key=len, reverse=True)
    rx = re.compile(r"(?<![\w.])(?:" + "|".join([re.escape(a) for a in alts] + [_NUMBER]) + r")(?![\w.])")
    return [(m.start(), m.end()) for m in rx.finditer(text)]


def _arg_position(before: str) -> bool:
    return re.search(r"[\w)\]}⟩] $", before) is not None


def _choose(texts: list, per_ex_opts: list, before: str) -> tuple:
    """(replacement, ambiguous flag) for one occurrence, or (None, reason)."""
    common = None
    for t, opts in zip(texts, per_ex_opts):
        names = set(opts.get(t, []))
        common = names if common is None else common & names
    same = len(set(texts)) == 1
    if not common:
        if same:
            return texts[0], False
        return None, f"the number takes the values {sorted(set(texts))} and equals no slot or hole in every exemplar (a computed constant)"
    if same and texts[0] in SMALL_LITERALS:
        return texts[0], True
    arg = _arg_position(before)

    def rank(name: str) -> tuple:
        paren_form = "(" in name
        return (name[0] != "#", paren_form != arg, int(re.sub(r"\D", "", name)), name)

    best = sorted(common, key=rank)[0]
    return best, same


def generalize(group: list) -> tuple:
    """`group`: [(tactic text, slots, holes)]. Returns (template text,
    ambiguous texts) or raises ProofError with the reason."""
    text0, slots0, holes0 = group[0]
    opts = [_options(s, h) for _, s, h in group]
    occ = _occurrences(text0, opts[0])
    fixed, pos = [], 0
    for a, b in occ:
        fixed.append(text0[pos:a])
        pos = b
    fixed.append(text0[pos:])
    rx = re.compile("".join(re.escape(f) + ("(.+?)" if i < len(occ) else "") for i, f in enumerate(fixed)), re.S)
    aligned = []
    for text, _, _ in group:
        m = rx.fullmatch(text)
        if not m:
            raise ProofError("the exemplars differ in tactic text outside their numbers")
        aligned.append(m.groups())
    out, amb = [], []
    for j, (a, b) in enumerate(occ):
        texts = [g[j] for g in aligned]
        rep, flag = _choose(texts, opts, text0[:a])
        if rep is None:
            raise ProofError(f"{flag} (at `{text0[max(0, a - 30):b + 10]}`)")
        if flag:
            amb.append((texts[0], rep))
        out.append((a, b, rep))
    tmpl = text0
    for a, b, rep in reversed(out):
        tmpl = tmpl[:a] + rep + tmpl[b:]
    for text, s, h in group:
        try:
            got = LS.fill_template(tmpl, s, h)
        except LS.TemplateError as exc:
            raise ProofError(f"the derived template does not refill: {exc}") from None
        if got != text:
            raise ProofError("the derived template does not refill to an exemplar byte for byte")
    return tmpl, amb


def fill_lines(lines: list, slots: dict, holes: list) -> list:
    """Tactic lines with every slot and hole filled; a slot the record does
    not bind is an error, never left in the text."""
    try:
        return [LS.fill_template(ln, slots, holes) for ln in lines]
    except LS.TemplateError as exc:
        raise LS.FillError("fill_error", f"proof line: {exc}") from None


def derive(lane, exemplars: list) -> ProofSet:
    """The ProofSet of one lane block from its exemplars (every source)."""
    from olympiad_data.tool_records import binding as B

    ps = ProofSet(B.block_id(lane), "derived-from-exemplars")
    groups: dict = {}
    for e in exemplars:
        outcome = exemplar_outcome(lane, e.header.get("kind"), e.guess)
        templates = outcome_templates(lane, outcome)
        if not templates:
            continue
        sig, tactics = split_body(e.body)
        holes = [h.strip() for h in e.header.get("hole", "").split(" ; ") if h.strip()]
        if not holes and outcome in (LS.VALUE_OUTCOME, LS.CLAIM_OUTCOME) and lane.hole_types():
            try:
                holes = LS.derive_holes(lane, e.guess)  # v2.2: no `hole:` header, the lane derives it
            except LS.FillError:
                continue
        sig_holes = holes if outcome == LS.VALUE_OUTCOME else []
        qnums = LS.question_numbers(e.question)
        hit = None
        for i, tmpl in enumerate(templates):
            try:
                m = LS.match_template(tmpl, sig, sig_holes, qnums)
            except LS.TemplateError:
                continue
            if m is not None:
                hit = (i if len(templates) > 1 else 0, m)
                break
        if hit is None:
            continue  # the linter reports a record that matches no template (L32)
        proof_holes = holes if outcome in (LS.VALUE_OUTCOME, LS.CLAIM_OUTCOME) else []
        groups.setdefault((outcome, hit[0]), []).append(("\n".join(tactics), hit[1].slots, proof_holes, (str(e.path), e.line)))
    for key, grp in sorted(groups.items()):
        ps.exemplars[key] = [g[3] for g in grp]
        try:
            tmpl, amb = generalize([g[:3] for g in grp])
        except ProofError as exc:
            ps.failed[key] = str(exc)
            continue
        ps.proofs[key] = tmpl.split("\n")
        ps.ambiguous += [(key[0], key[1], t, r) for t, r in amb]
    return ps


def proof_key_lines(ps: ProofSet, lane) -> list:
    """The derived proofs as STYLE v2.2 `proof:` lines (`<outcome>[#i] =>
    <tactic>`, surface i 1-based and written only when the outcome lists
    several templates; spaces after `=> ` beyond the base indent of 2), then
    comment lines for the outcomes that did not generalize and the ties."""
    out = []
    for (outcome, surface), lines in sorted(ps.proofs.items()):
        head = outcome + (f"#{surface + 1}" if len(outcome_templates(lane, outcome)) > 1 else "")
        for ln in lines:
            if not ln.startswith("  "):
                raise ProofError(f"{ps.block}: tactic line without the base indent: {ln!r}")
            out.append(f"proof: {head} => {ln[2:]}")
    for (outcome, surface), reason in sorted(ps.failed.items()):
        out.append(f"# NOT DERIVED {outcome}#{surface + 1}: {reason}")
    for outcome, surface, text, chosen in ps.ambiguous:
        out.append(f"# TIE {outcome}#{surface + 1}: {text!r} -> {chosen}")
    return out
