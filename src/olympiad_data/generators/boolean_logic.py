"""Stage 34 Boolean algebra and finite logic generators.

Rewritten under the 2026-07-19 teens-band trace grammar
(.agents/notes/archived/ai-notes/07-19-2026/Teens-Trace-Grammar/band_C/F34-boolean-logic.md):

- Formulas are SAMPLED from a small grammar (vars {P,Q,R}, ops ! & | -> ^,
  depth <=3); the equivalence lanes draw a TRUE transform ~half the time and a
  MUTATED (non-equivalent) target the other half, so the verdict carries
  information (the old lanes compared known-equivalent identities → constant
  ``equivalent``).
- Traces SHOW the truth-table rows / a mismatch witness / a classification
  count; the answer is the consequence, not a b64 blob (which now travels on
  ``Problem.cert_payload``).
- ASCII operator syntax (``!&|->^``) is used in the question AND the trace AND
  the payload — one syntax for one object (per F34 §6).

Every trace carries a ``route:`` tactic atom; the question states all data.
"""

from __future__ import annotations

import base64
import json
import random
from dataclasses import dataclass
from itertools import product
from typing import Callable, Optional

from olympiad_data.generators.trace_ops_assembly import append_two_leaf as _two_leaf
from olympiad_data.core.boolean_expr import classify, complexity, equivalent, eval_expr, parse_expr, variables
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace

__all__: list[str] = []

_CASE_TYPES = ("edge", "zero", "full", "boundary", "wide")
_EDGE_WEIGHT = 0.15


def _payload(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _L(xs) -> str:
    return "[" + ",".join(str(x) for x in xs) + "]"


# ---- small formula grammar (ASCII operators) ----
def _lit(rng, vs):
    v = rng.choice(vs)
    return f"!{v}" if rng.random() < 0.4 else v


def _formula(rng, vs, depth):
    if depth <= 0 or rng.random() < 0.3:
        return _lit(rng, vs)
    op = rng.choice(["&", "|", "->", "^"])
    return f"({_formula(rng, vs, depth - 1)}{op}{_formula(rng, vs, depth - 1)})"


def _rows(vs, *exprs):
    """Yield (bits_tuple, (val_expr1, val_expr2, ...)) over all assignments."""
    for bits in product((0, 1), repeat=len(vs)):
        asn = {v: bool(b) for v, b in zip(vs, bits)}
        yield bits, tuple(int(eval_expr(e, asn)) for e in exprs)


_TRUTH_OPS = ("&", "|", "^", "->")


def _depends_on_every(vs, rows) -> bool:
    """Does flipping each variable alone change the formula somewhere?

    A variable the formula ignores makes every row that varies only in it a
    duplicate, so the truth vector carries fewer bits than it declares rows --
    and a formula ignoring ALL of them is a tautology or a contradiction, whose
    vector is guessable without reading the formula at all. `rows` is the
    output of `_rows`, whose last value per row is the formula itself.
    """
    value = {bits: vals[-1] for bits, vals in rows}
    for i in range(len(vs)):
        flipped = ((*b[:i], 1 - b[i], *b[i + 1:]) for b in value)
        if all(value[b] == value[f] for b, f in zip(value, flipped)):
            return False
    return True


def _bitlabel(vs, bits) -> str:
    return "".join(vs) + "=" + "".join(str(b) for b in bits)


def _spin(q_core, surface, title, lane, rng):
    subject = title[:1].lower() + title[1:]
    variants = [
        f"{q_core} Data: {surface}.",
        f"{title}. {q_core} Given {surface}.",
        f"Decide this {subject}. Values: {surface}.",
        f"{q_core} Here {surface}.",
        f"Work the truth table. {q_core} Data: {surface}.",
        f"Task ({subject}): {q_core} Setup: {surface}.",
        f"{q_core} Use the stated data: {surface}.",
        f"Certify exactly. {q_core} Inputs: {surface}.",
    ]
    if lane == "edge":
        variants += [f"Edge case — {q_core} Check: {surface}.", f"Degenerate {subject}: {q_core} Data: {surface}."]
    return rng.choice(variants)


# --------------------------------------------------------------------------
# equivalence lane shared by 34.2/34.3/34.4/34.5/34.10 (flavored per substage)
# --------------------------------------------------------------------------
def _equiv_pair(rng, vs, want_equiv):
    phi = _formula(rng, vs, 2)
    tvphi = tuple(v[0] for _, v in _rows(vs, phi))
    for _ in range(300):
        psi = _formula(rng, vs, 2)
        tvpsi = tuple(v[0] for _, v in _rows(vs, psi))
        if want_equiv and tvpsi == tvphi and psi != phi:
            return phi, psi
        if not want_equiv and tvpsi != tvphi:
            return phi, psi
    # fallbacks
    return (phi, f"!!{phi}") if want_equiv else (phi, f"!{phi}")


def _equivalence_lane(rng, family, extra, q_core):
    vs = ("P", "Q")
    want = rng.random() < 0.5
    phi, psi = _equiv_pair(rng, vs, want)
    rows = list(_rows(vs, phi, psi))
    equiv = all(a == b for _, (a, b) in rows)
    ans = "equivalent" if equiv else "not_equivalent"
    surface = f"φ={phi}, ψ={psi}"
    data = {"family": "equivalence", "expr": phi, "target": psi, **extra}

    def steps(qs):
        t = Trace(qs).given(surface).goal("φ≡ψ?").route("equivalence")
        if equiv:
            for bits, (a, b) in rows:
                t.eval(f"{_bitlabel(vs, bits)} → φ={a}, ψ={b}")
            t.qed(f"agree={len(rows)}/{len(rows)} rows")
        else:
            bits, (a, b) = next((bits, v) for bits, v in rows if v[0] != v[1])
            t.eval(f"{_bitlabel(vs, bits)} → φ={a}, ψ={b}")
            t.wit(f"{_bitlabel(vs, bits)}, φ≠ψ")
            t.check(f"{a}≠{b} ✓")
        return t.answer(ans).build()
    return q_core, surface, ans, data, steps


def _b_equiv_demorgan(lane, rng):
    return _equivalence_lane(rng, "equivalence", {}, "Is the De Morgan / NNF transform correct (φ≡ψ)?")


# 34.3: the four implication forms of phi = (h->c), and the two that are equivalent to phi for every h, c.
_IMPLICATION_FORMS = {
    "converse": lambda h, c: f"({c}->{h})",
    "contrapositive": lambda h, c: f"(!{c}->!{h})",
    "inverse": lambda h, c: f"(!{h}->!{c})",
    "material": lambda h, c: f"(!{h}|{c})",
}
_EQUIVALENT_FORMS = frozenset({"contrapositive", "material"})
_IMPLICATION_TRIES = 20000


def _subformulas(node):
    """Every node of a parsed formula, the formula itself included."""
    yield node
    if node[0] == "not":
        yield from _subformulas(node[1])
    elif node[0] not in ("var", "const"):
        yield from _subformulas(node[1])
        yield from _subformulas(node[2])


def _degenerate_implication(vs, phi, psi) -> bool:
    """maintainer ruling R-2 (2026-10-05), D-40: a draw is degenerate when phi or psi has a subformula that is a
    tautology or a contradiction over P and Q (`(!Q&Q)`, `(P->P)`; the verdict then follows without the truth table,
    147 of 400 old draws), a connective whose two operands are the same formula (`(Q&Q)`, `(!P|!P)`: the node is its
    operand written twice; 71 of 359 admitted draws held one), or when phi does not use both letters (the answer's
    rows name P and Q, D-63 / N-74). Operands that differ in form and agree in value (`(!(P|Q)|(!P&!Q))`) are kept:
    seeing that they agree is the work."""
    if set(variables(phi)) != set(vs):
        return True
    rows = [dict(zip(vs, bits)) for bits in product((False, True), repeat=len(vs))]
    for text in (phi, psi):
        for node in _subformulas(parse_expr(text)):
            if len({eval_expr(node, row) for row in rows}) == 1:
                return True
            if node[0] not in ("var", "const", "not") and node[1] == node[2]:
                return True
    return False


def _b_equiv_implication(lane, rng):  # 34.3 implication variants
    # Maintainer ruling R-2 (2026-10-05), "one answer, not 2" (D-40). The old lane asked "Is psi the V of phi, and is it
    # equivalent?", stated the true V beside psi, and answered fields it never asked for:
    # - the variant name decided the verdict (contrapositive and material are always equivalent to phi; converse
    #   and inverse are not unless h and c agree): 388 of 400 draws guessed from the name;
    # - the witness was the first mismatching row in an order the question never stated (138 of 184 draws had two
    #   or more mismatching rows);
    # - 147 of 400 phi held a constant subformula (`(!Q&Q)`), 40 used one letter.
    # Now the name is a CLAIM about psi. psi is one of the four forms of phi, drawn so that the verdict is near one
    # half for every claimed name: the claimed form when it gives the drawn verdict, else a form of the other
    # class. Only the formulas decide the verdict. The question states what the answer holds and the row order.
    # The count the answer holds is drawn first (true rows of phi 1-3 when equivalent, mismatching rows 2-4 when
    # not), then formulas until one has it: left to the grammar, `trues=3` took 41% of all answers (820 of 2,000),
    # because a non-degenerate implication is false on one row far more often than on two or three. The converse
    # and the inverse differ from phi on the rows where h != c; one such row makes phi or psi a tautology, so a
    # non-degenerate draw has 2 to 4.
    vs = ("P", "Q")
    claim = rng.choice(sorted(_IMPLICATION_FORMS))
    want_equiv = rng.random() < 0.5
    pool = sorted(f for f in _IMPLICATION_FORMS if (f in _EQUIVALENT_FORMS) == want_equiv)
    form = claim if claim in pool else rng.choice(pool)
    target = rng.choice((1, 2, 3) if want_equiv else (2, 3, 4))
    for _ in range(_IMPLICATION_TRIES):
        hyp = _formula(rng, vs, 1)
        con = _formula(rng, vs, 2)
        phi = f"({hyp}->{con})"
        psi = _IMPLICATION_FORMS[form](hyp, con)
        if _degenerate_implication(vs, phi, psi):
            continue
        rows = list(_rows(vs, phi, psi))
        equiv = all(a == b for _, (a, b) in rows)
        if equiv != want_equiv:
            raise AssertionError(f"34.3: the {form} of {phi} gave the verdict {equiv}, the forms table says {want_equiv}")
        count = sum(a for _, (a, b) in rows) if equiv else sum(a != b for _, (a, b) in rows)
        if count == target:
            break
    else:
        raise RuntimeError(f"34.3: no non-degenerate {form} with count {target} in {_IMPLICATION_TRIES} draws")
    if equiv:
        trues = sum(a for _, (a, b) in rows)
        ans = f"equivalent,trues={trues}"
    else:
        mismatches = [bits for bits, (a, b) in rows if a != b]
        wit_bits = mismatches[0]
        wit = ",".join(f"{name}={bit}" for name, bit in zip(vs, wit_bits))
        ans = f"not_equivalent,mismatches={len(mismatches)},wit={wit}"
    surface = f"φ={phi}, ψ={psi}"
    data = {"family": "implication_variant", "expr": phi, "target": psi, "claim": claim, "form": form,
            "vars": list(vs)}

    def steps(qs):
        t = Trace(qs).given(surface).goal("φ≡ψ?").route("implication_variant")
        for bits, (a, b) in rows:
            t.eval(f"{_bitlabel(vs, bits)} → φ={a}, ψ={b}")
        if equiv:
            t.check(f"agree={len(rows)}/{len(rows)},trues={trues} ✓")
        else:
            t.wit(f"{_bitlabel(vs, wit_bits)}, φ≠ψ")
            t.check(f"mismatches={len(mismatches)}/{len(rows)},wit={wit} ✓")
        return t.answer(ans).build()
    q_core = (f"Is ψ equivalent to φ (φ≡ψ)? ψ is proposed as the {claim} of φ. If they are equivalent, give the "
              "number of rows where φ is true; if not, give the number of rows where they differ and the first of "
              "them, with rows ordered by P, then Q, false before true.")
    return q_core, surface, ans, data, steps


def _b_equiv_cnf(lane, rng):
    return _equivalence_lane(rng, "equivalence", {"normal_form": "cnf"}, "Is ψ a correct CNF-style transform of φ (φ≡ψ)?")


def _b_equiv_dnf(lane, rng):
    return _equivalence_lane(rng, "equivalence", {"normal_form": "dnf"}, "Is ψ a correct DNF-style transform of φ (φ≡ψ)?")


def _b_equiv_xor(lane, rng):
    return _equivalence_lane(rng, "equivalence", {"circuit": "xor"}, "Is the XOR-circuit expansion ψ equivalent to φ?")


# --------------------------------------------------------------------------
def _b_truth_eval(lane, rng):  # 34.1
    # WAS a single true/false bit: gen_em on a coin flip scores 50% whether or
    # not the model evaluated anything. A witness doesn't apply here (there is
    # no claim to refute or refine) so the fix is the task itself -- ask for
    # the truth VECTOR over every assignment, which is what "truth-table
    # evaluation" (this stage's own name) actually means and the single-row
    # version never delivered. The row order has to be nailed down identically
    # for the question, the trace, and the oracle, so it reuses `_rows` (the
    # same enumeration `_classify_bits` and the equivalence lanes already use)
    # rather than re-deriving standard binary counting a second time.
    #
    # Two variables only (4 rows), not three: measured over 600 draws, the
    # 8-row lane tokenizes to a 541 median / 571 max against the 512 ceiling --
    # every 3-variable draw would have truncated its own answer. The 4-row
    # lane measures 317 median / 335 max, comfortably inside budget.
    #
    # The three literals are drawn independently, so an unfiltered draw is
    # degenerate a third of the time: measured over 600 seeds, 10.2% of formulas
    # never mention Q (half the declared rows become copies of the other half,
    # and the vector collapses to a constant -- `1111` and `0000` alone covered
    # 31% of answers) and 26.2% contain a `(!P&!P)` twin subexpression whose
    # trace line reads `!P=1,!P=1 → 1&1=1`, a step that teaches nothing. Both
    # are rejected below: the vector must genuinely depend on EVERY declared
    # variable, which also rules out tautologies and contradictions for free,
    # and the inner operands must differ.
    vs = ("P", "Q")
    for _ in range(64):
        x, y, z = _lit(rng, vs), _lit(rng, vs), _lit(rng, vs)
        # All four connectives, not just &/|. `(x op y) op z` over literals with
        # only AND/OR is monotone in its literals, so 8 of the 16 two-variable
        # vectors -- every one needing XOR, including `0110` and `1001` -- were
        # unreachable no matter the seed. `^` and `->` are already this band's
        # vocabulary (`_b_equiv_xor`, `_formula`) and `eval_expr` evaluates them.
        op1, op2 = rng.choice(_TRUTH_OPS), rng.choice(_TRUTH_OPS)
        inner_expr = f"({x}{op1}{y})"
        phi = f"({inner_expr}{op2}{z})"
        rows = list(_rows(vs, x, y, z, inner_expr, phi))
        if x != y and _depends_on_every(vs, rows):
            break
    else:  # pragma: no cover - 64 consecutive rejections is ~1e-11
        raise RuntimeError("34.1: no non-degenerate formula in 64 draws")
    row_labels = ["".join(str(b) for b in bits) for bits, _ in rows]
    vector = "".join(str(vals[-1]) for _, vals in rows)
    surface = f"φ={phi}, order=({','.join(vs)}), rows={_L(row_labels)}"
    data = {"family": "truth_eval", "expr": phi, "vars": list(vs)}

    def steps(qs):
        t = Trace(qs).given(surface).goal("truth vector of φ").route("truth_eval")
        for label, (_bits, vals) in zip(row_labels, rows):
            xv, yv, zv, innerv, val = vals
            # One row per line, but every value in it is a consequence of the
            # last: row bits -> literal reads -> inner op -> outer op. Nothing
            # past `order=` in the question is asserted without being shown.
            t.eval(f"{label}: {x}={xv},{y}={yv},{z}={zv} → ({x}{op1}{y})={xv}{op1}{yv}={innerv} → φ={innerv}{op2}{zv}={val}")
        # The concatenation is an assembly of already-derived digits, not a new
        # claim -- each bit was independently produced on the row line above
        # this just glues them in row order. Stating it here (not cold on the
        # answer: line) is what lets the DSL see it as a value the trace
        # actually accounts for, rather than a number that appears from nowhere.
        t.check(f"vector={vector},trues={vector.count('1')}/{len(rows)} ✓")
        return t.answer(vector).build()

    q_core = ("Give φ's truth vector over every assignment, in the standard "
              "binary-counting order on the stated variables (the declared row order).")
    return q_core, surface, vector, data, steps


_CLASSIFY_TARGETS = ("tautology", "contradiction", "satisfiable")


def _classify_bits(vs, phi):
    rows = list(_rows(vs, phi))
    trues = [bits for bits, v in rows if v[0] == 1]
    if len(trues) == len(rows):
        return "tautology", rows, trues
    if not trues:
        return "contradiction", rows, trues
    return "satisfiable", rows, trues


def _sample_classified(rng, vs, target):
    """Return a formula whose genuine verdict == target.

    Random depth-3 formulas skew ~77% satisfiable / 16% tautology / 6%
    contradiction, so uniform sampling collapses the answer label to
    ``satisfiable``. We pick the target verdict first (uniform) and
    rejection-sample a natural formula; on the rare miss we CONSTRUCT a
    guaranteed instance from a random subformula (excluded-middle for
    tautology, its dual for contradiction). The verdict is always re-derived
    from the real truth table by the caller — never assumed.
    """
    for _ in range(120):
        cand = _formula(rng, vs, 3)
        if _classify_bits(vs, cand)[0] == target:
            return cand
    sub = _formula(rng, vs, 2)
    if target == "tautology":
        return f"({sub}|!{sub})"
    if target == "contradiction":
        return f"({sub}&!{sub})"
    return f"({vs[0]}&{vs[1]})"  # satisfiable (true only at all-1) — fallback never hit in practice


def _b_classify(lane, rng):  # 34.6 all three verdicts — target-balanced by construction
    vs = ("P", "Q")
    target = rng.choice(_CLASSIFY_TARGETS)
    phi = _sample_classified(rng, vs, target)
    ans, rows, trues = _classify_bits(vs, phi)
    surface = f"φ={phi}"
    data = {"family": "classification", "expr": phi}

    def steps(qs):
        t = Trace(qs).given(surface).goal("taut/contra/sat?").route("classify")
        if ans == "satisfiable":
            tb = trues[0]
            fb = next(bits for bits, v in rows if v[0] == 0)
            t.eval(f"{_bitlabel(vs, tb)} → φ=1")
            t.eval(f"{_bitlabel(vs, fb)} → φ=0")
            t.qed("true_row + false_row → satisfiable")
        else:
            for bits, v in rows:
                t.eval(f"{_bitlabel(vs, bits)} → φ={v[0]}")
            t.qed(f"true_rows={len(trues)}/{len(rows)}")
        return t.answer(ans).build()
    return "Classify the formula as tautology, contradiction, or satisfiable.", surface, ans, data, steps


def _b_simplification(lane, rng):  # 34.7 three-way
    vs = ("P", "Q")
    want = rng.choice(["valid", "not_equiv", "not_smaller"])
    phi = _formula(rng, vs, 3)
    tv = tuple(v[0] for _, v in _rows(vs, phi))
    if want == "not_equiv":
        for _ in range(200):
            psi = _formula(rng, vs, 2)
            if tuple(v[0] for _, v in _rows(vs, psi)) != tv:
                break
        else:
            psi = f"!{phi}"
    else:
        for _ in range(300):
            psi = _formula(rng, vs, 3)
            tvp = tuple(v[0] for _, v in _rows(vs, psi))
            if tvp == tv and psi != phi:
                if want == "valid" and complexity(psi) <= complexity(phi):
                    break
                if want == "not_smaller" and complexity(psi) > complexity(phi):
                    break
        else:
            psi = f"!!{phi}"  # equiv, larger -> not_smaller
    equiv = tuple(v[0] for _, v in _rows(vs, psi)) == tv
    smaller = complexity(psi) <= complexity(phi)
    if not equiv:
        ans = "invalid:not_equivalent"
    elif not smaller:
        ans = "invalid:not_smaller"
    else:
        ans = "valid_simplification"
    surface = f"φ={phi}, ψ={psi}"
    data = {"family": "simplification", "expr": phi, "target": psi}
    cphi, cpsi = complexity(phi), complexity(psi)
    rows = list(_rows(vs, phi, psi))

    def steps(qs):
        t = Trace(qs).given(surface).goal("φ≡ψ ∧ |ψ|≤|φ|?").route("simplify")
        if not equiv:
            bits, (a, b) = next((bits, v) for bits, v in rows if v[0] != v[1])
            t.eval(f"{_bitlabel(vs, bits)} → φ={a}, ψ={b}")
            t.wit(f"{_bitlabel(vs, bits)}, φ≠ψ")
            t.check(f"{a}≠{b} ✓")
        else:
            t.eval(f"φ≡ψ on all {len(rows)} rows")
            t.eval(f"|φ|={cphi}, |ψ|={cpsi}")
            t.gate(f"{cpsi}≤{cphi} {'✓' if smaller else '✗'}")
            t.check(f"equiv=1, smaller={1 if smaller else 0} ✓")
        return t.answer(ans).build()
    return "Is ψ a valid simplification of φ (equivalent and no larger)?", surface, ans, data, steps


def _b_forall(lane, rng):  # 34.8
    if lane == "edge" and rng.random() < 0.5:
        dom, pv = [], []
    else:
        # |D| IS the witness under "true" (`checked=N`), so its range is the
        # answer space of that branch. {2,3,4} left 3 possible answers there.
        n = rng.randint(2, 8)
        dom = sorted(rng.sample(range(1, 20), n))
        # Balance the ∀ verdict ~50/50: random predicates almost always yield a
        # false witness, so decide the outcome first then construct the ledger.
        if rng.random() < 0.5:  # target true: every element satisfies P
            pv = [1] * n
        else:  # target false: guarantee at least one false witness
            pv = [rng.randint(0, 1) for _ in range(n)]
            pv[rng.randrange(n)] = 0
    allt = all(pv)
    # `true`/`false` is one bit, so a coin flip scored 50% on gen_em. The answer
    # now carries the certificate, following the pattern 34.9 already uses:
    # refuting a universal claim means EXHIBITING a counterexample, and
    # establishing one means having checked every element. The least failing
    # index is canonical -- an arbitrary one would be a non-unique target.
    false_index = None if allt else pv.index(0)
    ans = (f"true,checked={len(dom)}" if allt
           else f"false,x={dom[false_index]}")
    surface = f"D={_L(dom)}, P={_L(pv)}"
    data = {"family": "quantifier", "quantifier": "forall", "domain": dom, "truth_values": [bool(x) for x in pv]}

    def steps(qs):
        t = Trace(qs).given(surface).goal("∀x∈D P(x)?").route("forall")
        if not dom:
            t.qed("D=∅ → ∀ vacuously true")
        elif allt:
            # `all P=1 over 3 elements → ∀=1` asserted the scan it claims to
            # have done. Conjoining the values performs it.
            t.eval("∧P=" + "∧".join(str(v) for v in pv) + f"=1 over {len(dom)}")
            t.qed(f"∀=1 checked={len(dom)}")
        else:
            t.eval(f"scan: least i with P=0 → i={false_index}, x={dom[false_index]}")
            t.wit(f"P({dom[false_index]})=0")
            t.check("0≠1 ✓")
        return t.answer(ans).build()
    return "Decide the finite universal claim ∀x∈D P(x) (including vacuous D).", surface, ans, data, steps


def _b_exists_witness(lane, rng):  # 34.9 witness question (was theorem-verdict)
    n = rng.randint(2, 4)
    dom = sorted(rng.sample(range(1, 20), n))
    pv = [rng.randint(0, 1) for _ in range(n)]
    if rng.random() < 0.6:
        pv[rng.randrange(n)] = 0
    idx = next((i for i, x in enumerate(pv) if x == 0), None)
    ans = "none" if idx is None else f"x={dom[idx]}"
    surface = f"D={_L(dom)}, P={_L(pv)}"
    data = {"family": "exists_witness", "domain": dom, "truth_values": [bool(x) for x in pv]}

    def steps(qs):
        t = Trace(qs).given(surface).goal("witness of ∃x¬P(x)").route("exists_witness")
        allp = "∧".join(str(x) for x in pv)
        t.eval(f"∀xP={allp}={1 if all(pv) else 0}")
        if idx is None:
            t.qed("no false P → ∃x¬P false")
        else:
            t.wit(f"¬P({dom[idx]})=1")
            t.check(f"P({dom[idx]})=0 ✓")
        return t.answer(ans).build()
    return "Give the least witness x∈D with ¬P(x) (or none).", surface, ans, data, steps


def _b_sat(lane, rng):  # 34.11
    vs = ("P", "Q")
    # Balance SAT vs UNSAT ~50/50: random depth-3 formulas are ~96% satisfiable,
    # so decide the outcome first then construct a formula with that verdict.
    # UNSAT == genuine contradiction; SAT == tautology or plain satisfiable.
    # The verdict is always re-derived from the real truth table below.
    if rng.random() < 0.5:
        target = rng.choice(("tautology", "satisfiable"))
    else:
        target = "contradiction"
    phi = _sample_classified(rng, vs, target)
    rows = list(_rows(vs, phi))
    trues = [bits for bits, v in rows if v[0] == 1]
    ans = "sat" if trues else "unsat"
    surface = f"φ={phi}"
    data = {"family": "sat", "expr": phi}

    def steps(qs):
        t = Trace(qs).given(surface).goal("SAT?").route("sat")
        if trues:
            t.wit(f"{_bitlabel(vs, trues[0])} → φ=1")
            t.check("witness satisfies φ ✓")
        else:
            for bits, v in rows:
                t.eval(f"{_bitlabel(vs, bits)} → φ={v[0]}")
            t.qed(f"true_rows=0/{len(rows)}")
        return t.answer(ans).build()
    return "Is φ satisfiable (give a witness) or unsatisfiable?", surface, ans, data, steps


def _b_assembly(lane, rng):  # 34.12 GENUINE 2-leaf: classification + true-row count
    phi = _formula(rng, ("P", "Q"), 3)
    vs = tuple(sorted(set(variables(phi)))) or ("P",)  # match the oracle's var set
    rows = list(_rows(vs, phi))
    trues = [b for b, v in rows if v[0] == 1]
    cls = "tautology" if len(trues) == len(rows) else ("contradiction" if not trues else "satisfiable")
    ans = f"class={cls},true_rows={len(trues)}"
    surface = f"φ={phi}"
    data = {"family": "bool_assembly", "expr": phi, "leaves": ["L_c", "L_t"], "answer": ans}

    def steps(qs):
        t = Trace(qs, max_lines=11).given(surface).goal("classify φ, count true rows").route("assembly")
        return _two_leaf(
            t, "L_t", f"true_rows={len(trues)}/{len(rows)}",
            "L_c", f"class={cls}",
            "bool_true_rows", "bool_classification", ans)
    return "Assemble the classification of φ and its true-row count.", surface, ans, data, steps


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    problem_type: str
    builder: Callable


class _Stage34Base(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    @property
    def problem_types(self) -> list[str]:
        return [self._spec.problem_type, *_CASE_TYPES]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        if problem_type is None:
            lane = "edge" if rng.random() < _EDGE_WEIGHT else "standard"
        elif problem_type in _CASE_TYPES:
            lane = "edge"
        elif problem_type == self._spec.problem_type:
            lane = "standard"
        else:
            raise ValueError(f"unsupported problem_type {problem_type!r}; expected {self.problem_types!r}")
        q_core, surface, answer, data, steps_fn = self._spec.builder(lane, rng)
        question = _spin(q_core, surface, self._spec.title, lane, rng)
        steps = steps_fn(question)
        payload = _payload({**data, "answer": answer, "stage": self._spec.stage})
        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self._spec.stage,
            domain=Domain.COMBINATORICS,
            problem_type=self._spec.problem_type,
            difficulty=difficulty,
            symbolic_answer=answer,
            cert_payload=payload,
        )


_SPECS = (
    _Spec("34.1", "boolean_logic_34_1", "TruthTableEvaluationGenerator", "truth-table evaluation", "truth_table_evaluation", _b_truth_eval),
    _Spec("34.2", "boolean_logic_34_2", "DeMorganNnfGenerator", "De Morgan and NNF", "de_morgan_nnf", _b_equiv_demorgan),
    _Spec("34.3", "boolean_logic_34_3", "ImplicationVariantsGenerator", "implication variants", "implication_variants", _b_equiv_implication),
    _Spec("34.4", "boolean_logic_34_4", "CnfConversionGenerator", "CNF conversion", "cnf_conversion", _b_equiv_cnf),
    _Spec("34.5", "boolean_logic_34_5", "DnfConversionGenerator", "DNF conversion", "dnf_conversion", _b_equiv_dnf),
    _Spec("34.6", "boolean_logic_34_6", "LogicClassificationGenerator", "tautology contradiction satisfiable", "logic_classification", _b_classify),
    _Spec("34.7", "boolean_logic_34_7", "BooleanSimplificationGenerator", "Boolean simplification", "boolean_simplification", _b_simplification),
    _Spec("34.8", "boolean_logic_34_8", "FiniteQuantifierGenerator", "finite quantifiers", "finite_quantifiers", _b_forall),
    _Spec("34.9", "boolean_logic_34_9", "QuantifierNegationGenerator", "quantifier witness", "quantifier_negation", _b_exists_witness),
    _Spec("34.10", "boolean_logic_34_10", "CircuitEquivalenceGenerator", "circuit equivalence", "circuit_equivalence", _b_equiv_xor),
    _Spec("34.11", "boolean_logic_34_11", "SatUnsatGenerator", "SAT and UNSAT", "sat_unsat", _b_sat),
    _Spec("34.12", "boolean_logic_34_12", "LogicProofAssemblyGenerator", "logic proof assembly", "logic_proof_assembly", _b_assembly),
)


def _register(spec: _Spec) -> None:
    cls = type(
        spec.class_name,
        (_Stage34Base,),
        {"__module__": __name__, "_spec": spec, "__doc__": f"Generator for {spec.stage}: {spec.title}."},
    )
    globals()[spec.class_name] = GeneratorRegistry.register(spec.registry)(cls)
    __all__.append(spec.class_name)


for _spec in _SPECS:
    _register(_spec)
