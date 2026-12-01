"""Lean statement builders (Spec 03 §3.6, T-401).

The contract: a builder, given Lean terms built from the transcribed question
and the value read from the DSL answer, writes the signature line that the
existing, kernel-checked lane block writes for the same draw, byte for byte.

Every case below is an existing lane block (file and line in `lean_blocks.jsonl`)
and every question is a live draw of the training path (`Drawer(1.0)`), keyed
(stage, lane, seed). The expected line is the live fill of the lane block
(`lane_spec.fill_lean`), so a change to either side fails here. The case
functions are the op half of a future op lane: they pick question atoms
(`m`/`n` references, never a literal the question does not state) and name
the builder. They cover the question surfaces the seeds draw; the whole-lane
check over the T-101 baseline pool is `ignored/spec03/lean/builders_vs_baseline.log`.

The printer and `Statement` mechanics are tested on their own below: Lean
precedence, the binder tail, the two negation spellings, and the hole spans
that `lane_spec.statement_at` and `uniqueness_theorem` read.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import pytest

from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as L
from olympiad_data.tool_records.ops.transcribe import transcribe

X = L.ident("x")


# ---------------------------------------------------------------- the op half of each case

def answer_value(lane, guess):
    """The value of the DSL answer at the lane's comparator type (§7)."""
    outcome = LS.outcome_of(lane, guess)
    typ, read = LS.outcome_typing(lane, outcome, guess)
    return LS.read_answer(lane, guess, typ, read)


def spans(atoms, kind):
    return [m for m in atoms.math if m.residue is None and m.kind == kind]


def objective(atoms):
    """The objective of an extremum question: its last expression span that is
    not a lone variable (`over $x>0$`, `for positive $x$` name the variable)."""
    return [m for m in spans(atoms, "Expr") if m.node.kind != "sym"][-1]


def numbers_after(q, atoms, marker):
    """The question numbers written after the text `marker`, in order."""
    start = q.index(marker)
    pos = [m.start() for m in LS._qnum_matches(q)]
    return [n for n, p in zip(atoms.numbers, pos) if p > start]


def numbers_within(q, atoms, span):
    pos = [m.start() for m in LS._qnum_matches(q)]
    return [n for n, p in zip(atoms.numbers, pos) if span.start <= p < span.end]


def filter_card(domain: L.Term, var: str, typ: str, pred: L.Term) -> L.Term:
    return L.method(domain, "filter", L.fun_(var, typ, pred))


def op_linear_congruence_solutions(q, guess, lane):
    a = transcribe(q)
    m = a.ref("m1")
    lhs, rhs = m.parts
    mod = L.span_term(m.modulus) if m.modulus is not None else L.number_term(a.numbers[-1])
    pred = L.binop(L.binop(L.span_term(lhs), "%", mod), "=", L.binop(L.span_term(rhs), "%", mod))
    return L.value_eq(filter_card(L.app("Finset.range", mod), "x", "ℕ", pred), answer_value(lane, guess), "Finset ℕ")


def op_count_not_divisible(q, guess, lane):
    a = transcribe(q)
    lo, hi, d = (L.number_term(a.ref(f"n{i}")) for i in (1, 2, 3))
    s = filter_card(L.app("Finset.Icc", lo, hi), "n", "ℕ", L.not_(L.binop(d, "∣", L.ident("n"))))
    return L.value_eq(L.dot(s, "card"), answer_value(lane, guess), "ℕ")


def op_wilson_residue(q, guess, lane):
    a = transcribe(q)
    n = L.number_term(a.numbers[-1])
    lhs = L.binop(L.app("Nat.factorial", L.binop(n, "-", L.term("1"))), "%", n)
    return L.value_eq(lhs, answer_value(lane, guess), "ℕ")


def op_phi_tau_sigma(q, guess, lane):
    """φ, τ, σ of n: n is the question's number, or `n = a * b` for a stated
    product (a defining equation, STYLE §5.2)."""
    a = transcribe(q)
    nums = [L.number_term(x) for x in a.numbers]
    if len(nums) == 1:
        n, b = nums[0], L.NO_BINDERS
    else:
        n = L.ident("n")
        b = L.Binders().data("n", "ℕ").hyp(L.binop(n, "=", L.binop(nums[0], "*", nums[1])))
    divisors = L.app("Nat.divisors", n)
    phi, tau, sigma = answer_value(lane, guess)
    return L.value_eqs([(L.app("Nat.totient", n), phi, "ℕ"), (L.dot(divisors, "card"), tau, "ℕ"),
                        (L.big_op("∑", "d", divisors, L.ident("d")), sigma, "ℕ")], b)


def op_two_square_pairs(q, guess, lane):
    """`{(x, y) : ℕ × ℕ | x ≤ y ∧ x ^ 2 + y ^ 2 = N} = S`, N the question's last number."""
    x, y, two = L.ident("x"), L.ident("y"), L.term("2")
    n = L.number_term(transcribe(q).numbers[-1])
    prop = L.conj(L.binop(x, "≤", y), L.binop(L.binop(L.binop(x, "^", two), "+", L.binop(y, "^", two)), "=", n))
    return L.value_eq(L.set_of("(x, y)", "ℕ × ℕ", prop), answer_value(lane, guess), "Set (ℕ × ℕ)")


def op_root_set(q, guess, lane):
    """`{x : ℤ | quadratic = 0} = S`, the quadratic the question's equation."""
    (eq,) = spans(transcribe(q), "Eq")
    (var,) = eq.symbols
    return L.value_eq(L.set_of(var, "ℤ", L.span_term(eq)), answer_value(lane, guess), "Set ℤ")


def op_zero_term_square(q, guess, lane):
    """`x^2+y^2=N` with one of x, y set to 0: the set of the other."""
    a = transcribe(q)
    zero = re.search(r"\b([xy])=0\b", q).group(1)
    var = "y" if zero == "x" else "x"
    n = L.number_term([m for m in a.numbers if m.merged not in ("0", "2")][-1])
    sq = {v: L.binop(L.term("0") if v == zero else L.ident(v), "^", L.term("2")) for v in "xy"}
    prop = L.binop(L.binop(sq["x"], "+", sq["y"]), "=", n)
    return L.value_eq(L.set_of(var, "ℕ", prop), answer_value(lane, guess), "Set ℕ")


def labelled(q, atoms, label):
    """The question number written right after `label` (`a=`, `(ab+1)=`)."""
    for n, m in zip(atoms.numbers, LS._qnum_matches(q)):
        if q[: m.start()].endswith(label):
            return n
    raise LookupError(label)


def op_vieta_flip_set(q, guess, lane):
    """`{a : ℤ | a ≠ a₀ ∧ a ^ 2 + b₀ ^ 2 = k * (a * b₀ + 1)} = {a'}` (25.21), or
    the same with b flipped when the question flips the root in b. The pair
    is written `a=…, b=…` or `(a, b) = (…, …)`."""
    at = transcribe(q)
    try:
        a0, b0 = (labelled(q, at, lab) for lab in ("a=", "b="))
    except LookupError:
        a0, b0 = numbers_after(q, at, "(a, b) = (")[:2]
    a0, b0 = L.number_term(a0), L.number_term(b0)
    k = L.number_term(labelled(q, at, "(ab+1)="))
    two, one = L.term("2"), L.term("1")
    if re.search(r"root in b\b", q):
        v = L.ident("b")
        prop = L.conj(L.binop(v, "≠", b0),
                      L.binop(L.binop(L.binop(a0, "^", two), "+", L.binop(v, "^", two)), "=",
                              L.binop(k, "*", L.binop(L.binop(a0, "*", v), "+", one))))
        return L.value_singleton(L.set_of("b", "ℤ", prop), answer_value(lane, guess), "ℤ")
    v = L.ident("a")
    prop = L.conj(L.binop(v, "≠", a0),
                  L.binop(L.binop(L.binop(v, "^", two), "+", L.binop(b0, "^", two)), "=",
                          L.binop(k, "*", L.binop(L.binop(v, "*", b0), "+", one))))
    return L.value_singleton(L.set_of("a", "ℤ", prop), answer_value(lane, guess), "ℤ")


def op_vieta_flip_pair(q, guess, lane):
    """`{p : ℤ × ℤ | p.1 = b₀ ∧ p.2 ≠ a₀ ∧ p.2 ^ 2 + b₀ ^ 2 - k * p.2 * b₀ = c} = {(b₀, a')}` (26.18)."""
    import sympy as sp
    at = transcribe(q)
    a0, b0 = (L.number_term(n) for n in numbers_after(q, at, "(a, b)=")[:2])
    (eq,) = spans(at, "Eq")
    sa, sb = sp.symbols("a b")
    k = -eq.parts[0].value.coeff(sa * sb)
    c = eq.parts[1].value
    p1, p2, two = L.dot(L.ident("p"), "1"), L.dot(L.ident("p"), "2"), L.term("2")
    quad = L.binop(L.binop(L.binop(p2, "^", two), "+", L.binop(b0, "^", two)), "-",
                   L.binop(L.binop(L.term(str(k)), "*", p2), "*", b0))
    c_t = L.term(str(c)) if c >= 0 else L.neg(L.term(str(-c)))
    prop = L.conj(L.binop(p1, "=", b0), L.binop(p2, "≠", a0), L.binop(quad, "=", c_t))
    return L.value_singleton(L.set_of("p", "ℤ × ℤ", prop), answer_value(lane, guess), "ℤ × ℤ")


def op_projection(q, guess, lane):
    """`{p ∈ D | ∀ q ∈ D, (z - p) ^ 2 ≤ (z - q) ^ 2} = {p₀}` with `D = Set.Icc a b` (66.5).
    The question writes `z` onto `[a,b]` in words, or `\\Pi_{[a,b]}(z)`: the
    transcriber keeps that span as `unknown-command` residue, and its numbers
    are the question's `a`, `b`, `z` in order."""
    a = transcribe(q)
    (pi,) = [m for m in a.math if m.residue is not None and m.text.startswith("\\Pi_{[")] or [None]
    if pi is not None:
        lo, hi, z = (L.number_term(n) for n in numbers_within(q, a, pi))
        return projection_statement(z, lo, hi, answer_value(lane, guess))
    eqs = spans(a, "Eq")
    z = L.span_term(eqs[0].parts[1]) if eqs else L.span_term(spans(a, "Expr")[0])  # `z=−7` or `of $1$`
    (iv,) = [m for m in a.math if m.text.startswith("[") and (m.residue is not None or m.kind == "Interval")]
    lo, hi = (L.number_term(n) for n in numbers_within(q, a, iv))  # W-TR: "onto the interval $[a,b]$" is read
    return projection_statement(z, lo, hi, answer_value(lane, guess))


def projection_statement(z, lo, hi, value):
    d = L.ident("D")
    b = L.Binders().data("D", "Set ℝ").hyp(L.binop(d, "=", L.app("Set.Icc", lo, hi)))
    sq = lambda v: L.binop(L.binop(z, "-", L.ident(v)), "^", L.term("2"))  # noqa: E731
    closest = L.set_sep("p", d, L.binder_mem("∀", "q", d, L.binop(sq("p"), "≤", sq("q"))))
    return L.value_singleton(closest, value, "ℝ", b)


def op_crt(q, guess, lane):
    """A congruence system: the question writes (residue, modulus) pairs in
    order (`x ≡ 20 (mod 30)`, `4 mod 18`, `$x\\equiv 0\\pmod{15}$`); the
    variable is the question's letter, `n` when it writes none."""
    a = transcribe(q)
    nums = [L.number_term(n) for n in a.numbers]
    pairs = list(zip(nums[0::2], nums[1::2]))
    m = re.search(r"\b([xn])\s*(?:≡|\\equiv)", q)
    var = m.group(1) if m else "n"
    if guess == "no solution":
        return L.crt(var, pairs)
    return L.crt(var, pairs, answer_value(lane, guess))


def op_reciprocal_minimum(q, guess, lane):
    a = transcribe(q)
    constraints = tuple(L.span_term(r) for r in spans(a, "Rel")) or (L.binop(L.term("0"), "<", X),)
    s = L.extremum_set(L.span_term(objective(a)), ["x"], "ℝ", constraints)
    return L.is_least(s, answer_value(lane, guess), "ℝ")


def op_square_extremum(builder):
    def op(q, guess, lane):
        a = transcribe(q)
        s = L.extremum_set(L.span_term(objective(a)), ["x"], "ℝ")
        return builder(s, answer_value(lane, guess), "ℝ")
    return op


def op_least_not_prime(q, guess, lane):
    a = transcribe(q)
    poly = a.ref("m1")
    (var,) = poly.symbols
    s = L.set_of(var, "ℕ", L.not_(L.app("Nat.Prime", L.span_term(poly))))
    return L.is_least(s, answer_value(lane, guess), "ℕ")


def op_interval_maximum(q, guess, lane):
    a = transcribe(q)
    chains = spans(a, "Chain")
    if chains:
        constraints = (L.span_term(chains[0]),)
    else:
        (interval,) = [m for m in a.math if m.text.startswith("[") and (m.residue is not None or m.kind == "Interval")]
        lo, hi = (L.number_term(n) for n in numbers_within(q, a, interval))
        constraints = (L.binop(lo, "≤", X), L.binop(X, "≤", hi))
    s = L.extremum_set(L.span_term(objective(a)), ["x"], "ℝ", constraints)
    return L.is_greatest(s, answer_value(lane, guess), "ℝ")


def op_fixed_sum_product(q, guess, lane):
    a = transcribe(q)
    (eq,) = spans(a, "Eq")
    s = L.extremum_set(L.span_term(objective(a)), list(eq.symbols), "ℝ", (L.span_term(eq),))
    return L.is_greatest(s, answer_value(lane, guess), "ℝ")


def op_square_target(q, guess, lane):
    a = transcribe(q)
    e, r, m = (L.number_term(a.ref(f"n{i}")) for i in (1, 2, 3))
    prop = L.binder_term("∃", ["x"], f"ZMod {m.arg()}", L.binop(L.binop(X, "^", e), "=", r))
    return L.verdict(prop, guess == "solution exists")


def op_same_color(q, guess, lane):
    a = transcribe(q)
    c = [L.number_term(a.ref(f"n{i}")) for i in (1, 2, 3, 4)]
    two = L.term("2")
    prop = L.binop(L.binop(L.binop(c[0], "+", c[1]), "%", two), "=", L.binop(L.binop(c[2], "+", c[3]), "%", two))
    return L.verdict(prop, guess == "same color")


def op_lte_hypotheses(q, guess, lane):
    a = transcribe(q)
    p, b, e = (L.number_term(n) for n in numbers_after(q, a, "p=")[:3])
    prop = L.conj(L.app("Nat.Prime", p), L.app("Odd", p), L.binop(p, "∣", L.binop(b, "-", L.term("1"))),
                  L.not_(L.binop(p, "∣", b)), L.binop(e, "≠", L.term("0")))
    return L.verdict(prop, guess == "LTE applies")


def op_square_of_divisor(q, guess, lane):
    a = transcribe(q)
    d, n, two = L.number_term(a.ref("n1")), L.ident("n"), L.term("2")
    b = L.Binders().data("n", "ℤ").hyp(L.binop(d, "∣", n))
    return L.claim(L.binop(L.binop(d, "^", two), "∣", L.binop(n, "^", two)), b)


def op_even_power_nonneg(q, guess, lane):
    a = transcribe(q)
    var = re.search(r"\b([a-z])\^\d", q).group(1)
    e = labelled(q, a, f"{var}^")
    k = L.ident(var)
    return L.claim(L.binder_term("∀", [var], "ℤ", L.binop(L.binop(k, "^", L.number_term(e)), "≥", L.term("0"))))


def op_power_bounds(q, guess, lane):
    a = transcribe(q)
    n = L.ident("n")
    base, sq, cube = (labelled(q, a, lab) for lab in ("n>=", "n^2>=", "n^3>="))
    b = L.Binders().data("n", "ℤ").hyp(L.binop(n, "≥", L.number_term(base)))
    prop = L.conj(L.binop(L.binop(n, "^", L.term("2")), "≥", L.number_term(sq)),
                  L.binop(L.binop(n, "^", L.term("3")), "≥", L.number_term(cube)))
    return L.claim(prop, b)


@dataclass(frozen=True)
class Case:
    builder: str
    stage: str
    lane: str
    op: object
    seeds: tuple


CASES = [
    # 14.3 `injective_collapse` is an op lane since T-502: there is no template to compare with. Its op
    # (`ops.lean.injective_collapse`, built with `value_eq`) is pinned against the template lane's bodies in
    # tests/tool_records/ops/test_lean_pilot_ops.py, and matched it on every draw of seeds 1-400 (S3-LN t403.py).
    Case("value_eq", "16.10", "inverse_exists", op_linear_congruence_solutions, (1, 2, 3)),
    Case("value_eq", "16.10", "inverse_blocked", op_linear_congruence_solutions, (7,)),
    Case("value_eq", "16.10", "linear_congruence_many", op_linear_congruence_solutions, (5,)),
    Case("value_eq", "15.1", "not_divisible_count", op_count_not_divisible, (14,)),
    Case("value_eq", "16.22", "factorial_mod_n", op_wilson_residue, (1, 2, 3)),
    Case("value_eqs", "16.12", "phi_tau_sigma", op_phi_tau_sigma, (2, 6, 10)),
    Case("value_eqs", "23.4", "phi_tau_sigma", op_phi_tau_sigma, (2, 6)),
    Case("value_eqs", "16.12", "coprime_product", op_phi_tau_sigma, (5, 7)),
    Case("value_eqs", "23.4", "noncoprime_product_gate", op_phi_tau_sigma, (9, 11)),
    Case("value_eq", "16.24", "two_square_pairs", op_two_square_pairs, (1, 2, 3)),
    Case("value_eq", "26.16", "vieta_integer_roots", op_root_set, (1, 2)),
    Case("value_eq", "16.25", "zero_term_square", op_zero_term_square, (1, 2, 3)),
    Case("value_singleton", "25.21", "vieta_root_flip", op_vieta_flip_set, (1, 2, 3, 6, 7, 8)),
    Case("value_singleton", "66.5", "interval_projection_left", op_projection, (2, 6, 14, 29, 37, 43)),
    Case("value_singleton", "26.18", "vieta_root_flip", op_vieta_flip_pair, (1, 2)),
    Case("crt", "16.9", "compatible_pair", op_crt, (1, 8)),
    Case("crt", "16.23", "congruence_pair", op_crt, (1, 2)),
    Case("crt", "23.13", "compatible_graph", op_crt, (6,)),
    Case("crt", "23.13", "incompatible_graph", op_crt, (1, 3)),
    Case("is_least", "13.1", "positive_reciprocal_minimum", op_reciprocal_minimum, (1, 2, 3, 32)),
    Case("is_least", "13.8", "completed_square_minimum", op_square_extremum(L.is_least), (3, 8, 314)),
    Case("is_least", "25.16", "least_composite_witness", op_least_not_prime, (1, 2, 3, 4, 5)),
    Case("is_greatest", "13.8", "completed_square_maximum", op_square_extremum(L.is_greatest), (12, 13)),
    Case("is_greatest", "13.7", "absolute_value_interval_maximum", op_interval_maximum, (1, 6, 7, 25, 68)),
    Case("is_greatest", "13.4", "linear_endpoint_bound", op_interval_maximum, (1, 3, 4, 8, 22, 39, 49, 231)),
    Case("is_greatest", "13.6", "fixed_sum_product_maximum", op_fixed_sum_product, (1, 2, 3)),
    Case("verdict", "16.20", "square_target", op_square_target, (3, 5)),
    Case("verdict", "15.5", "checker_jump_color", op_same_color, (5, 6, 17)),
    Case("verdict", "16.19", "lte_branch", op_lte_hypotheses, (7, 9, 11, 12)),
    Case("claim", "24.17", "core", op_square_of_divisor, (1, 2)),
    Case("claim", "24.21", "core", op_even_power_nonneg, (1, 2, 4, 5, 6, 7)),
    Case("claim", "24.5", "core", op_power_bounds, (1, 5)),
]


@pytest.fixture(scope="module")
def family():
    import lean_templates  # the pre-T-606 template lanes of bands 24-27 (S3-LQ)

    return lean_templates.family()


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def lean_lane(family, stage, lane):
    return family.blocks[(stage, lane)]["lean"]


def test_every_builder_has_three_blocks(family):
    per = {}
    for c in CASES:  # a lane block is its (file, line): 16.10's three lanes share one
        lane = lean_lane(family, c.stage, c.lane)
        per.setdefault(c.builder, set()).add((lane.path, lane.line))
    blocks = {b: len(v) for b, v in per.items()}
    assert set(blocks) == {"value_eq", "value_singleton", "value_eqs", "crt", "is_least", "is_greatest", "verdict", "claim"}
    assert all(n >= 3 for n in blocks.values()), blocks


@pytest.mark.parametrize("case", CASES, ids=lambda c: f"{c.builder}-{c.stage}-{c.lane}")
def test_builder_writes_the_existing_statement(case, family, drawer):
    lane = lean_lane(family, case.stage, case.lane)
    for seed in case.seeds:
        d = drawer.draw_lane(case.stage, case.lane, seed)
        assert d is not None, (case.stage, case.lane, seed)
        filled = LS.fill_lean(lane, d.question, d.answer)
        st = case.op(d.question, d.answer, lane)
        assert st.signature == filled.signature, (seed, d.question)
        assert st.kind == LS.outcome_kind(filled.outcome), (seed, filled.outcome)
        if st.kind == "value":
            assert list(st.holes) == list(filled.holes), seed


@pytest.mark.parametrize("case", [c for c in CASES if c.builder in ("value_eq", "value_singleton", "value_eqs", "is_least", "is_greatest")
                                  or (c.builder == "crt" and c.lane != "incompatible_graph")],
                         ids=lambda c: f"{c.builder}-{c.stage}-{c.lane}")
def test_builder_statement_is_the_lane_statement_at_any_value(case, family, drawer):
    """`statement_at` over the builder's hole spans is the lane's own
    `statement_at` over its template match: the checks built from either
    (u, controls, rv) are the same text."""
    lane = lean_lane(family, case.stage, case.lane)
    d = drawer.draw_lane(case.stage, case.lane, case.seeds[0])
    filled = LS.fill_lean(lane, d.question, d.answer)
    st = case.op(d.question, d.answer, lane)
    names = [f"v{k}" for k in range(1, len(st.holes) + 1)]
    assert st.statement_at(names) == LS.statement_at(filled.signature, filled.match, names)
    other = ["(-3)"] * len(st.holes)
    assert st.statement_at(other) == LS.statement_at(filled.signature, filled.match, other)


# ---------------------------------------------------------------- printer

def span(text, **kw):
    return transcribe(f"${text}$", **kw).ref("m1")


@pytest.mark.parametrize("text, lean", [
    ("x^2-14x+54", "x ^ 2 - 14 * x + 54"),
    ("-x^2-8x-7", "-x ^ 2 - 8 * x - 7"),
    ("(x-3)^2", "(x - 3) ^ 2"),
    ("2x + 64/x^2", "2 * x + 64 / x ^ 2"),
    ("|x+16|", "|x + 16|"),
    ("x - (y + 2)", "x - (y + 2)"),
    ("x>0", "0 < x"),
    ("x>=3", "3 ≤ x"),
    ("t^2-207t+10,692=0", "t ^ 2 - 207 * t + 10692 = 0"),
])
def test_span_prints_in_lean_precedence(text, lean):
    assert L.span_term(span(text)).text == lean


def test_span_calls_and_argument_parentheses():
    assert L.span_term(span("f(-7x-7)=f(3x-7)", functions={"f"})).text == "f (-7 * x - 7) = f (3 * x - 7)"
    assert L.span_term(span("f(x)=f(-5)", functions={"f"})).text == "f x = f (-5)"
    assert L.span_term(span("f(-x)=f(2x)", functions={"f"})).text == "f (-x) = f (2 * x)"


def test_unary_minus_keeps_the_question_grouping():
    three_x = L.binop(L.term("3"), "*", X)
    assert L.neg(three_x).text == "-(3 * x)"
    assert L.span_term(span("-(3x)+1")).text == "-(3 * x) + 1"
    assert L.span_term(span("-7x+1")).text == "-7 * x + 1"
    assert L.neg(L.neg(L.term("3"))).text == "-(-3)"  # never `--3`, a Lean comment
    assert L.binop(L.neg(L.term("2")), "^", L.term("2")).text == "(-2) ^ 2"


def test_big_operator_body_stops_before_plus():
    """Mathlib's `∑ x ∈ s, f` holds its body at precedence 67: `+` ends the
    body, `*` does not (checked in Lean 2026-09-30: `∑ d ∈ Finset.range 3,
    d + 1 = 4` and `∑ d ∈ Finset.range 3, 2 * d = 6` both pass)."""
    s = L.app("Finset.range", L.term("3"))
    d = L.ident("d")
    assert L.big_op("∑", "d", s, L.binop(d, "+", L.term("1"))).text == "∑ d ∈ Finset.range 3, (d + 1)"
    assert L.big_op("∑", "d", s, L.binop(L.term("2"), "*", d)).text == "∑ d ∈ Finset.range 3, 2 * d"
    total = L.binop(L.big_op("∑", "d", s, d), "+", L.term("1"))
    assert total.text == "∑ d ∈ Finset.range 3, d + 1"
    assert L.app("f", L.big_op("∏", "d", s, d)).text == "f (∏ d ∈ Finset.range 3, d)"


def test_flip_keeps_the_question_relation_when_asked():
    assert L.span_term(span("x>0"), flip=False).text == "x > 0"


def test_binder_tail_is_bare_only_in_last_position():
    ex = L.binder_term("∃", ["x"], "ZMod 7", L.binop(X, "=", L.term("3")))
    last = L.conj(L.term("P"), ex)
    assert last.text == "P ∧ ∃ x : ZMod 7, x = 3" and last.open_right
    assert L.conj(ex, L.term("P")).text == "(∃ x : ZMod 7, x = 3) ∧ P"
    assert L.binop(last, "↔", L.term("Q")).text == "(P ∧ ∃ x : ZMod 7, x = 3) ↔ Q"
    assert L.not_(ex).text == "¬ ∃ x : ZMod 7, x = 3"


def test_negation_spellings():
    eq = L.binop(L.binop(L.term("3"), "+", L.term("2")), "%", L.term("2"))
    rel = L.binop(eq, "=", L.term("1"))
    assert L.negate(rel).text == "¬ (3 + 2) % 2 = 1"
    assert L.negate(rel, "rel").text == "(3 + 2) % 2 ≠ 1"
    mem = L.binop(L.term("p"), "∈", L.term("S"))
    assert L.negate(mem, "rel").text == "p ∉ S"
    both = L.conj(L.term("P"), L.term("Q"))
    assert L.negate(both).text == "¬ (P ∧ Q)"
    assert L.negate(both, "rel").text == "¬ (P ∧ Q)"


def test_negative_number_is_parenthesized_in_argument_position():
    q = "Is $x^2$ zero on $[-35,-13]$?"
    a = transcribe(q)
    (iv,) = [m for m in a.math if m.residue is not None]
    lo, hi = (L.number_term(n) for n in numbers_within(q, a, iv))
    assert (lo.text, lo.arg(), hi.arg()) == ("-35", "(-35)", "(-13)")
    assert L.number_term(numbers_within(q, a, iv)[0], signed=False).text == "35"


# ---------------------------------------------------------------- statements

def test_value_statement_spans_and_uniqueness_text():
    st = L.is_least(L.extremum_set(L.span_term(span("x + 121/x")), ["x"], "ℝ", (L.binop(L.term("0"), "<", X),)), -7, "ℝ")
    assert st.signature == "theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = x + 121 / x} (-7) := by"
    assert st.statement_at(["v1"]) == "IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = x + 121 / x} v1"
    u = st.uniqueness()
    assert u.split("\n")[0] == "theorem u : ∀ (v1 : ℝ), (IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = x + 121 / x} v1) → v1 = -7 := by"
    assert u.split("\n")[1:3] == ["  intro v1 h", "  exact h.unique t"]
    assert u.split("\n")[3] == "theorem ht : type_of% (fun v1 => IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = x + 121 / x} v1) = (ℝ → Prop) := rfl"


def test_closed_equality_uniqueness_and_binder_statements_need_the_op():
    st = L.value_eq(L.app("Nat.factorial", L.term("5")), 120, "ℕ")
    assert st.uniqueness_proof == "  intro v1 h\n  exact h.symm.trans t"
    b = L.Binders().data("x", "ℝ").hyp(L.binop(X, "=", L.term("2")))
    with_binders = L.value_eq(X, 2, "ℝ", b)
    assert with_binders.signature == "theorem t (x : ℝ) (h1 : x = 2) : x = 2 := by"
    assert with_binders.uniqueness_proof is None
    with pytest.raises(L.LeanBuildError, match="no_uniqueness_proof"):
        with_binders.uniqueness()


def test_hypotheses_are_numbered_in_order_and_witness_is_flagged():
    b = L.Binders().data("n", "ℤ").hyp(L.binop(L.term("147"), "∣", L.ident("n"))).hyp(L.binop(L.ident("n"), "≥", L.term("0")))
    assert b.text == "(n : ℤ) (h1 : 147 ∣ n) (h2 : n ≥ 0)" and b.next_h == 3
    assert L.claim(L.term("True"), b).needs_witness
    defining = L.Binders().data("n", "ℕ").hyp(L.binop(L.ident("n"), "=", L.term("25")))
    assert not L.claim(L.term("True"), defining).needs_witness


def test_set_hole_renders_ascending_and_empty():
    lhs = L.term("S")
    assert L.value_eq(lhs, {9, 3, 6, 0}, "Finset ℕ").signature == "theorem t : S = {0, 3, 6, 9} := by"
    assert L.value_eq(lhs, set(), "Finset ℕ").signature == "theorem t : S = ∅ := by"


def test_builders_refuse_what_they_have_no_rule_for():
    with pytest.raises(LS.FillError, match="hole_type_unsupported"):
        L.value_eq(L.term("S"), 1, "Polynomial ℤ")
    with pytest.raises(L.LeanBuildError, match="extremum_set"):
        L.is_least(L.binop(X, "+", L.term("1")), 1, "ℝ")
    with pytest.raises(L.LeanBuildError, match="candidate_name"):
        L.extremum_set(X, ["v"], "ℝ")
    with pytest.raises(L.LeanBuildError, match="unsupported_span"):
        L.span_term(span("3.5%"))
    with pytest.raises(L.LeanBuildError, match="bad_identifier"):
        L.Binders().data("2x", "ℝ")


def test_body_derives_the_open_line():
    st = L.value_eq(L.term("π"), 0, "ℝ")
    assert st.body(["norm_num"]).split("\n")[:2] == ["import Mathlib", "open Real"]
    assert L.value_eq(L.term("y"), 0, "ℝ").body(["rfl"]).split("\n")[1].startswith("theorem t")


def test_claim_witness_is_the_lane_witness(family, drawer):
    """`Statement.witness` writes the `w` that `lane_spec.check_theorems`
    writes for the lane (24.17: `(h1 : d ∣ n)` holds at n = 0). The lane's
    `witness:` line names lane slots (`#q1`), so the op supplies the proof."""
    lane = lean_lane(family, "24.17", "core")
    d = drawer.draw_lane("24.17", "core", 2)
    filled = LS.fill_lean(lane, d.question, d.answer)
    st = op_square_of_divisor(d.question, d.answer, lane)
    extra, names = LS.check_theorems(lane, filled.outcome, filled.surface, filled.signature, filled.match, filled.holes)
    div = transcribe(d.question).numbers[0].value
    assert names == ("t", "w") and st.witness([f"exact ⟨0, dvd_zero {div}⟩"]) == extra
    with pytest.raises(L.LeanBuildError, match="no_witness_needed"):
        L.claim(L.term("True")).witness(["trivial"])


# ---------------------------------------------------------------- exclusivity (T-404)

def op_right_angle(q, guess, lane):
    """10.18: `∠ A C B = π / 2` or `≠`, at the question's three points. The
    lane writes each coordinate as `#(k)` (a negative in parentheses inside a
    `!₂[…]` literal): reproduced here to compare, flagged F-7 in lean-recipes.md."""
    a = transcribe(q)
    pts = [L.number_term(n) for n in a.numbers[:6]]
    if re.search(r"on the", q):
        pts = pts[2:6] + pts[:2]
    vec = lambda x, y: L.Term(f"!₂[{x.arg()}, {y.arg()}]", L.ATOM)  # noqa: E731
    A, B, C = vec(pts[0], pts[1]), vec(pts[2], pts[3]), vec(pts[4], pts[5])
    angle = L.Term(f"∠ ({A.text} : EuclideanSpace ℝ (Fin 2)) {C.text} {B.text}", L.APP)
    prop = L.binop(angle, "=", L.term("π / 2"))
    return L.verdict(prop, guess == "right angle", negation="rel")


def test_exclusivity_from_statements_is_the_lane_exclusivity(family, drawer):
    """10.18 writes its outcomes `∠ … = π / 2` and `∠ … ≠ π / 2`. Since T-405
    L-2 that is a `P` / `¬ P` pair (Mathlib's `a ≠ b` is `¬ (a = b)`), so
    neither `lane_spec.exclusivity_part` nor `lean.exclusivity` writes a
    refutation; before L-2 both wrote the same `r1` (S3-4L). The `r1` of a
    verdict from the op's statements is `test_crt_checks_are_the_lane_checks`
    (the value record refutes `no solution`)."""
    lane = lean_lane(family, "10.18", "right_angle_at_c")
    done = set()
    for seed in range(1, 40):
        d = drawer.draw_lane("10.18", "right_angle_at_c", seed)
        if d is None or d.answer in done:
            continue
        done.add(d.answer)
        filled = LS.fill_lean(lane, d.question, d.answer)
        own = op_right_angle(d.question, d.answer, lane)
        assert own.signature == filled.signature, (seed, d.question)
        other_label = next(k for k in lane.label_outcomes() if k != filled.outcome)
        other = op_right_angle(d.question, other_label, lane)
        lane_text, lane_names = LS.check_theorems(lane, filled.outcome, filled.surface, filled.signature, filled.match, [])
        parts, names = L.exclusivity(own, {other_label: other}, {other_label: lane.refutes()[other_label]})
        assert ("\n".join(parts), ("t", *names)) == (lane_text, lane_names) == ("", ("t",))
    assert len(done) == 2


def test_exclusivity_of_a_negation_pair_is_empty_and_a_value_outcome_is_quantified(family, drawer):
    lane = lean_lane(family, "16.20", "square_target")
    d = drawer.draw_lane("16.20", "square_target", 3)
    own = op_square_target(d.question, d.answer, lane)
    other_label = next(k for k in lane.label_outcomes() if k != d.answer)
    assert L.exclusivity(own, {other_label: op_square_target(d.question, other_label, lane)}, {}) == ([], [])
    v = L.value_eq(L.term("S"), {1, 2}, "Finset ℕ")
    parts, names = L.exclusivity(own, {"(value)": v}, {"(value)": ["decide +kernel"]})
    assert names == ["rv", "htrv"]
    assert parts[0] == "theorem rv : ¬ (∃ (v1 : Finset ℕ), S = v1) := by\n  decide +kernel"
    with pytest.raises(L.LeanBuildError, match="no_refutation"):
        L.exclusivity(own, {"(value)": v}, {})


def crt_checks(lane, d):
    """`u` from `lane_spec.uniqueness_part` over the builder's match, then the
    exclusivity theorems from `lean.exclusivity` over the other outcome's statement."""
    filled = LS.fill_lean(lane, d.question, d.answer)
    own = op_crt(d.question, d.answer, lane)
    if filled.outcome == LS.VALUE_OUTCOME:
        other_label, other = "no solution", op_crt(d.question, "no solution", lane)
        u = LS.uniqueness_part(lane, filled.outcome, own.signature, own.match, list(own.holes))
    else:
        other_label = LS.VALUE_OUTCOME
        other = op_crt(d.question, "0 mod 1", lane)  # the value outcome's statement; its holes become v1, v2
        u = None
    parts, names = L.exclusivity(own, {other_label: other}, {other_label: lane.refutes()[other_label]})
    ours = ("\n".join(([u] if u else []) + parts), ("t", *(["u", "ht"] if u else []), *names))
    return filled, ours


def test_crt_checks_are_the_lane_checks(family, drawer):
    """16.23 has a valued outcome and `no solution`: from the value record the
    other outcome is refuted as `r1`, from the no-solution record the value
    outcome as `rv : ¬ ∃ (v1 : ℕ) (v2 : ℕ), …` with its hole-type check."""
    lane = lean_lane(family, "16.23", "congruence_pair")
    seen = set()
    for seed in (1, 2):
        d = drawer.draw_lane("16.23", "congruence_pair", seed)
        filled, ours = crt_checks(lane, d)
        seen.add(filled.outcome)
        lane_checks = LS.check_theorems(lane, filled.outcome, filled.surface, filled.signature, filled.match, filled.holes)
        assert ours == lane_checks, (seed, ours[1], lane_checks[1])
    assert seen == {LS.VALUE_OUTCOME, "no solution"}

