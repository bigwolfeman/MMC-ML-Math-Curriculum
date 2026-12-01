"""Lean proof recipes (Spec 03 §3.6, T-402).

A recipe is a named tactic script with typed holes (`ops/lean.py`). The
contract here: filled from the question and the answer (never from the lane
body), a recipe writes the tactic lines of the existing, kernel-checked lane
block for the same draw, byte for byte. The one exception is a recipe that
replaces a flagged form (`IMPROVED` below): its test pins the proposed form
and the kernel run (`ignored/spec03/lean/kernel_recipes.py`) is its only
proof of truth.

Every question is a live draw (`Drawer(1.0)`), keyed (stage, lane, seed).
The kernel times per recipe are in `docs/specs/03-tool-program-compiler/lean-recipes.md`.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import pytest
import sympy as sp

from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as L
from olympiad_data.tool_records.ops.transcribe import transcribe

X = sp.Symbol("x")


def answer_value(lane, guess):
    outcome = LS.outcome_of(lane, guess)
    typ, read = LS.outcome_typing(lane, outcome, guess)
    return LS.read_answer(lane, guess, typ, read)


def lit(value, typ="ℝ") -> L.Term:
    """A value as a Lean term; a negative literal is a `neg` term so that
    argument positions parenthesize it."""
    text = LS.lean_literal(sp.nsimplify(value), typ)
    return L.term(text) if not text.startswith("-") else L.neg(L.term(text[1:]))


def objective(atoms):
    return [m for m in atoms.math if m.residue is None and m.kind == "Expr" and m.node.kind != "sym"][-1]


def interval(q, atoms):
    """The closed interval of an extremum question: a chain span `a ≤ x ≤ b`
    or a written `[a,b]` (transcriber residue `pair-or-interval`, or a closed
    `Interval` after the prose cue `interval`, W-TR), as two sympy numbers."""
    chains = [m for m in atoms.math if m.residue is None and m.kind == "Chain"]
    if chains:
        return chains[0].parts[0].value, chains[0].parts[-1].value
    closed = [m for m in atoms.math if m.residue is None and m.kind == "Interval" and m.closed]
    if closed:
        return tuple(p.value for p in closed[0].parts)
    (iv,) = [m for m in atoms.math if m.residue is not None and m.text.startswith("[")]
    pos = [m.start() for m in LS._qnum_matches(q)]
    lo, hi = [n.value for n, p in zip(atoms.numbers, pos) if iv.start <= p < iv.end]
    return lo, hi


# ---------------------------------------------------------------- the op half of each case

def op_none(name):
    return lambda q, guess, lane: L.recipe(name)


def op_reciprocal_minimum(q, guess, lane):
    w = answer_value(lane, guess) / 2
    return L.recipe("extremum_sos", witness=[lit(w)], variables=["x"], constraints=1,
                    hints=[L.binop(L.ident("x"), "-", lit(w))], clear_denominators=True)


def op_square_extremum(q, guess, lane):
    """min of x² + bx + c: the square (2x + b)²; max of −x² + bx + c: (b − 2x)²."""
    f = objective(transcribe(q)).value
    a2, b = f.coeff(X, 2), f.coeff(X, 1)
    w = -b / (2 * a2)
    two_x = L.binop(L.term("2"), "*", L.ident("x"))
    hint = L.binop(two_x, "+" if b >= 0 else "-", lit(abs(b))) if a2 > 0 else L.binop(lit(b), "-", two_x)
    return L.recipe("extremum_sos", witness=[lit(w)], variables=["x"], constraints=0, hints=[hint],
                    clear_denominators=False)


def op_fixed_sum_product(q, guess, lane):
    a = transcribe(q)
    (eq,) = [m for m in a.math if m.residue is None and m.kind == "Eq"]
    half = eq.parts[1].value / 2
    return L.recipe("extremum_sos", witness=[lit(half), lit(half)], variables=list(eq.symbols), constraints=1,
                    hints=[L.binop(L.ident("x"), "-", L.ident("y"))], clear_denominators=False)


def endpoint(q, guess, lane):
    a = transcribe(q)
    f = objective(a).value
    best = answer_value(lane, guess)
    lo, hi = interval(q, a)
    return lo if f.subs(X, lo) == best else hi


def op_linear_endpoint(q, guess, lane):
    return L.recipe("extremum_linear", witness=[lit(endpoint(q, guess, lane))], variables=["x"], constraints=2)


def op_abs_endpoint(q, guess, lane):
    return L.recipe("extremum_abs", witness=[lit(endpoint(q, guess, lane))], variables=["x"], constraints=2)


def op_quadratic_least_root(q, guess, lane):
    a = transcribe(q)
    eqs = [m for m in a.math if m.residue is None and m.kind == "Eq"]
    r1 = answer_value(lane, guess)
    if eqs:
        (eq,) = eqs
        (var,) = eq.symbols
        total = -sp.Poly(eq.parts[0].value, sp.Symbol(var)).all_coeffs()[1]
        return L.recipe("quadratic_least_root", var=var, roots=[lit(r1, "ℤ"), lit(total - r1, "ℤ")], excluded=False)
    total = int(re.search(r"\bsum[= ]([0-9,]+)", q).group(1).replace(",", ""))
    return L.recipe("quadratic_least_root", var="v", roots=[lit(r1, "ℤ"), lit(total - r1, "ℤ")], excluded=True)


def op_pell(q, guess, lane):
    d = re.search(r"x\^2-([0-9,]+)y\^2=1", q).group(1).replace(",", "")
    _, y0 = answer_value(lane, guess)
    return L.recipe("pell_fundamental", d=L.term(d), y0=L.term(str(y0)))


def op_triangle_sum(q, guess, lane):
    a, b, c = "A", "B", "C"
    return L.recipe("linarith_facts", facts=[
        L.term(f"EuclideanGeometry.angle_add_angle_add_angle_eq_pi {c} h1.symm"),
        L.term(f"EuclideanGeometry.angle_comm {b} {a} {c}"),
        L.term(f"EuclideanGeometry.angle_comm {a} {c} {b}")])


def op_derangements(q, guess, lane):
    return L.recipe("derangement_count", n=L.number_term(transcribe(q).numbers[0]))


def op_norm_num(defs, lemmas=()):
    return lambda q, guess, lane: L.recipe("norm_num_closed", defs=defs, lemmas=list(lemmas))


def op_residue_cases(q, guess, lane):
    """`e % m` for every integer: the variable and modulus from the question,
    `≠` from the answer (`x^2!=3 mod 4`), a constant term from the answer's sum."""
    var = re.search(r"\b([a-z])\^[0-9]", q).group(1)
    m = re.search(r"mod(?:ulo)? ?\(?([0-9]+)", q).group(1)
    negated = "!=" in guess or "≠" in guess
    return L.recipe("residue_cases", var=var, m=L.term(m), negated=negated, sums="+" in guess)


def op_root_flip(q, guess, lane):
    """Vieta flip `a -> a'`: the kept root is the answer, the excluded root is
    the question's value of the replaced variable."""
    name = re.search(r"replace ([a-z]) by", q).group(1)
    old = re.search(rf"\b{name}=([0-9,]+)", q).group(1).replace(",", "")
    return L.recipe("root_set_by_factor", var=name, roots=[lit(answer_value(lane, guess), "ℤ"), L.term(old)], gate=1, eq=2)


def argset_objective(atoms):
    """`f(x)=e` gives e; else the last expression span."""
    for m in atoms.math:
        if m.residue is None and m.kind == "Eq" and m.parts[0].node.kind == "call":
            return m.parts[1].value
    return objective(atoms).value


def argset_domain(q, atoms):
    """`range` (no interval), or the interval head and its ends: under the
    caller's `pairs="interval"` `[a,b]` is a closed interval and `(a,b)` an
    open one (in these lanes a pair of numbers is always one; "the open
    interval $(0,2)$" says so itself). W-TR: before, `[a,b]` was residue."""
    for m in atoms.math:
        if m.residue is None and m.kind == "Interval":
            return ("Icc" if m.closed else "Ioo"), tuple(p.value for p in m.parts)
        if m.residue is not None and m.text[:1] == "[":
            pos = [n.start() for n in LS._qnum_matches(q)]
            lo, hi = [n.value for n, p in zip(atoms.numbers, pos) if m.start <= p < m.end]
            return "Icc", (lo, hi)
    return "range", None


def op_extremum_argset(q, guess, lane):
    """The witness is the answer's point. A linear objective closes by linarith;
    a quadratic by nlinarith, with the square (x − w)² when w is interior
    (a vertex), none at an endpoint."""
    a = transcribe(q, functions={"f"}, pairs="interval")
    f = argset_objective(a)
    _, (w,) = answer_value(lane, guess)
    domain, ends = argset_domain(q, a)
    x = L.ident("x")
    if sp.degree(f, X) == 1:
        close, hints = "linarith", []
    elif ends is not None and w in ends:
        close, hints = "nlinarith", []
    else:
        close, hints = "nlinarith", [x if w == 0 else L.minus(x, lit(w))]
    return L.recipe("extremum_argset", defs=1 if domain == "range" else 2, witness=lit(w), domain=domain,
                    close=close, hints=hints)


def op_extremum_argset_finite(q, guess, lane):
    a = transcribe(q, functions={"f"})
    _, (w,) = answer_value(lane, guess)
    # a listed set: a `FiniteSet` or `x\\in{…}` span (W-TR; before, transcriber residue)
    (d,) = [m for m in a.math if "{" in m.text and (m.residue is not None or m.kind in ("FiniteSet", "Member"))]
    size = d.text[d.text.index("{"):].count(",") + 1
    return L.recipe("extremum_argset_finite", defs=2, witness=lit(w), size=size, punctured="1/(" in q)


def op_table(kind):
    """The recipe of the 14.3 table lanes (T-403): `surjective_preimage` with the
    codomain the question states (the domain when it states one set), and
    `table_preimage` after the signature's hypotheses. S3-LQ dropped the
    unused `Set.MapsTo`/`Set.BijOn` hypothesis (N-15, N-15b): `SurjOn` is h1
    and both proofs introduce h4 first."""
    def op(q, guess, lane):
        nums = [n.merged for n in transcribe(q).numbers]
        if kind == "surjective":
            cod = nums[0:3] if " on $" in q else nums[3:6]
            return L.recipe("surjective_preimage", surj=1, next=4, value=L.term(guess),
                            codomain=L.term("{" + ", ".join(cod) + "}"), size=3)
        return L.recipe("table_preimage", next=4, size=3)
    return op


@dataclass(frozen=True)
class Case:
    recipe: str
    stage: str
    lane: str
    op: object
    seeds: tuple


CASES = [
    Case("decide", "16.20", "square_target", op_none("decide"), (3, 5)),
    Case("decide", "15.5", "checker_jump_color", op_none("decide"), (5, 17)),
    Case("decide", "16.19", "lte_branch", op_none("decide"), (7, 9)),
    Case("decide", "15.1", "not_divisible_count", op_none("decide"), (14,)),
    Case("decide", "16.10", "inverse_exists", op_none("decide"), (1, 2)),
    Case("subst_decide", "16.12", "noncoprime_product_gate", lambda q, g, l: L.recipe("subst_decide", defs=1), (9, 11, 12)),
    Case("subst_decide", "16.12", "coprime_product", lambda q, g, l: L.recipe("subst_decide", defs=1), (5, 7, 13)),
    Case("subst_decide", "23.4", "coprime_product", lambda q, g, l: L.recipe("subst_decide", defs=1), (5, 7, 13)),
    Case("decide", "16.12", "phi_tau_sigma", op_none("decide"), (2, 6, 10)),
    Case("gate_reject", "16.11", "euler_invalid", op_none("gate_reject"), (1,)),
    Case("gate_reject", "23.1", "euler_invalid", op_none("gate_reject"), (1, 3, 4)),
    Case("crt_iff", "16.9", "compatible_pair", op_none("crt_iff"), (1, 8)),
    Case("crt_iff", "16.23", "congruence_pair", op_none("crt_iff"), (1,)),
    Case("crt_iff", "23.13", "compatible_graph", op_none("crt_iff"), (6,)),
    Case("crt_iff_false", "16.23", "congruence_pair", lambda q, g, l: L.recipe("crt_iff_false", var="x"), (2,)),
    Case("crt_iff_false", "23.13", "incompatible_graph", lambda q, g, l: L.recipe("crt_iff_false", var="x"), (1, 3)),
    Case("injective_collapse", "14.3", "injective_collapse",
         lambda q, g, l: L.recipe("injective_collapse", inj=1, eq=2), (1, 2, 4, 21)),
    Case("surjective_preimage", "14.3", "surjective_missing_preimage", op_table("surjective"), (7, 9, 13, 36)),
    Case("table_preimage", "14.3", "bijective_inverse_lookup", op_table("bijective"), (5, 10, 19, 24, 37)),
    Case("extremum_sos", "13.1", "positive_reciprocal_minimum", op_reciprocal_minimum, (1, 3)),
    Case("extremum_sos", "13.8", "completed_square_minimum", op_square_extremum, (3, 314)),
    Case("extremum_sos", "13.8", "completed_square_maximum", op_square_extremum, (12, 13)),
    Case("extremum_sos", "13.6", "fixed_sum_product_maximum", op_fixed_sum_product, (1, 2)),
    Case("extremum_linear", "13.4", "linear_endpoint_bound", op_linear_endpoint, (1, 3, 8, 22)),
    Case("extremum_abs", "13.7", "absolute_value_interval_maximum", op_abs_endpoint, (1, 6, 25, 68)),
    Case("least_by_cases", "25.16", "least_composite_witness", lambda q, g, l: L.recipe("least_by_cases", var="n"),
         (1, 2, 4)),
    Case("quadratic_least_root", "23.8", "integrality_gate", op_quadratic_least_root, (5, 13, 16)),
    Case("quadratic_least_root", "23.8", "positive_gate", op_quadratic_least_root, (1, 3, 15)),
    Case("tree_degree_sum", "15.2", "tree_degree_sum", lambda q, g, l: L.recipe("tree_degree_sum", tree=1), (7, 9, 11)),
    Case("tree_degree_sum", "15.17", "formula", lambda q, g, l: L.recipe("tree_degree_sum", tree=1), (10, 14, 28)),
    Case("tree_edges", "15.8", "tree_edges", lambda q, g, l: L.recipe("tree_edges", tree=1), (3, 8, 15)),
    Case("handshake", "15.20", "regular_degree", lambda q, g, l: L.recipe("handshake", hyps=2), (5, 6)),
    Case("handshake", "15.20", "regular_edges", lambda q, g, l: L.recipe("handshake", hyps=1), (1, 2, 3)),
    Case("ring", "24.4", "core", op_none("ring"), (1, 2, 3)),
    Case("ring", "24.19", "core", op_none("ring"), (1, 2, 3)),
    Case("pell_fundamental", "16.21", "pell_first_solution", op_pell, (1,)),
    Case("pell_fundamental", "16.14", "first_solution", op_pell, (2, 6)),
    Case("linarith_facts", "9.1", "triangle_sum", op_triangle_sum, (2, 10, 19)),
    Case("derangement_count", "15.11", "formula", op_derangements, (6, 19, 32)),
    Case("derangement_count", "15.9", "derangements_inclusion_exclusion", op_derangements, (9, 11, 12)),
    Case("norm_num_closed", "24.16", "triangle_area2", op_norm_num(3), (1, 2)),
    Case("norm_num_closed", "24.22", "square_nonneg_bound", op_norm_num(0), (1, 2)),
    Case("norm_num_closed", "66.1", "box_membership_in", op_norm_num(1), (14,)),
    Case("norm_num_closed", "27.16", "incidence_on_circle",
         op_norm_num(0, ("EuclideanSpace.dist_sq_eq", "Fin.sum_univ_two", "Real.dist_eq")), (1,)),
    Case("norm_num_closed", "11.20", "circumcentre_point",
         op_norm_num(0, ("EuclideanSpace.dist_eq", "Fin.sum_univ_two", "Real.dist_eq", "sq_abs")), (1,)),
    Case("residue_cases", "24.6", "core", op_residue_cases, (1, 2)),
    Case("residue_cases", "25.8", "core", op_residue_cases, (1,)),
    Case("residue_cases", "25.9", "core", op_residue_cases, (1,)),
    Case("residue_cases", "25.3", "core", op_residue_cases, (1,)),
    Case("residue_cases", "25.20", "core", op_residue_cases, (1,)),
    Case("residue_cases", "25.17", "core", op_residue_cases, (1,)),
    Case("root_set_by_factor", "25.21", "vieta_root_flip", op_root_flip, (1,)),
    Case("extremum_argset", "65.5", "decreasing_endpoint_max", op_extremum_argset, (1, 4)),
    Case("extremum_argset", "65.3", "quadratic_gate_linear", op_extremum_argset, (9,)),
    Case("extremum_argset", "65.4", "open_interval_interior_max", op_extremum_argset, (1, 3)),
    Case("extremum_argset", "65.3", "quadratic_vertex_min", op_extremum_argset, (2,)),
    Case("extremum_argset", "65.3", "quadratic_vertex_interval_endpoint", op_extremum_argset, (13, 16)),
    # dual since W-API (2026-10-06): seeds 1 and 319 draw Python; 3, 4, 59 hold the Lean records
    Case("extremum_argset", "66.3", "boundary_no_stationary_min", op_extremum_argset, (3, 4, 59)),
    Case("extremum_argset", "66.3", "stationary_global_min", op_extremum_argset, (2, 6, 10)),
    Case("extremum_argset_finite", "65.1", "reciprocal_min_gate", op_extremum_argset_finite, (2,)),
    Case("extremum_argset_finite", "65.6", "assembly_domain_filter_min", op_extremum_argset_finite, (8,)),
    Case("extremum_argset_finite", "65.2", "finite_negative_max", op_extremum_argset_finite, (9,)),
]

# recipes that replace a flagged existing form (lean-recipes.md §Flags): their
# lines differ from the lane body on purpose, and only the kernel run proves them.
IMPROVED = {"pell_fundamental"}
# single lanes a recipe replaces with its standard form (lean-recipes.md §Flags)
IMPROVED_LANES = {("25.3", "core"), ("25.20", "core"), ("25.17", "core"), ("66.3", "stationary_global_min")}


@pytest.fixture(scope="module")
def family():
    import lean_templates  # the pre-T-606 template lanes of bands 24-27 (S3-LQ)

    return lean_templates.family()


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def proof_lines(filled) -> list:
    """The tactic lines of a filled lane body, the 2-space block indent removed."""
    lines = filled.body.split("\n")
    at = next(i for i, s in enumerate(lines) if s.startswith("theorem t"))
    return [s[2:] for s in lines[at + 1:]]


def test_every_recipe_has_a_case_and_every_case_names_a_recipe():
    assert {c.recipe for c in CASES} == set(L.RECIPES)


@pytest.mark.parametrize("case", [c for c in CASES if c.recipe not in IMPROVED and (c.stage, c.lane) not in IMPROVED_LANES],
                         ids=lambda c: f"{c.recipe}-{c.stage}-{c.lane}")
def test_recipe_writes_the_existing_proof(case, family, drawer):
    """A template lane: the recipe writes the fill's proof lines. An op lane
    (T-502, 14.3) has no template; its reference is the record block the
    family file holds for the seed, rendered from the template lane before the
    migration (`ignored/spec03/s3-ln/t403.py` checked every seed 1-400)."""
    lane = family.blocks[(case.stage, case.lane)]["lean"]
    records = {e.seed: e for e in family.exemplars_of(case.stage, case.lane) if e.tool == "lean"} if lane.is_op_lane else {}
    for seed in case.seeds:
        d = drawer.draw_lane(case.stage, case.lane, seed)
        assert d is not None, (case.stage, case.lane, seed)
        if lane.is_op_lane:
            body = records[seed].body.split("\n")
            at = next(i for i, ln in enumerate(body) if ln.startswith("theorem t"))
            want = [ln[2:] for ln in body[at + 1:]]
        else:
            want = proof_lines(LS.fill_lean(lane, d.question, d.answer))
        assert case.op(d.question, d.answer, lane) == want, (seed, d.question)


# ---------------------------------------------------------------- the pell recipe replaces a flagged form

def test_pell_recipe_names_its_bound_variable_apart_and_skips_the_empty_search(family, drawer):
    lane = family.blocks[("16.21", "pell_first_solution")]["lean"]
    d = drawer.draw_lane("16.21", "pell_first_solution", 1)
    lines = op_pell(d.question, d.answer, lane)
    assert lines == ["refine ⟨by norm_num, ?_⟩", "rintro ⟨x, y⟩ ⟨h1, h2⟩",
                     "have h3 : ∀ k < 16, 0 < k → ¬ IsSquare (579 * k ^ 2 + 1) := by decide +kernel",
                     "have h4 : 16 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩",
                     "exact ⟨by nlinarith, h4⟩"]
    old = proof_lines(LS.fill_lean(lane, d.question, d.answer))
    assert [a == b for a, b in zip(lines, old)] == [True, True, False, True, True]
    assert L.recipe("pell_fundamental", d=L.term("3"), y0=L.term("1")) == [
        "refine ⟨by norm_num, ?_⟩", "rintro ⟨x, y⟩ ⟨h1, h2⟩", "exact ⟨by nlinarith, h1⟩"]


# ---------------------------------------------------------------- typed holes

@pytest.mark.parametrize("name, holes, code", [
    ("injective_collapse", {"inj": 0, "eq": 2}, "hole_type"),
    ("injective_collapse", {"inj": True, "eq": 2}, "hole_type"),
    ("injective_collapse", {"inj": 1}, "recipe_holes"),
    ("injective_collapse", {"inj": 1, "eq": 2, "extra": 3}, "recipe_holes"),
    ("crt_iff_false", {"var": "2x"}, "bad_identifier"),
    ("crt_iff_false", {"var": L.term("x")}, "hole_type"),
    ("extremum_linear", {"witness": [], "variables": ["x"], "constraints": 2}, "hole_type"),
    ("extremum_linear", {"witness": ["3"], "variables": ["x"], "constraints": 2}, "hole_type"),
    ("extremum_linear", {"witness": [L.term("3")], "variables": ["x", "y"], "constraints": 2}, "hole_value"),
    ("extremum_sos", {"witness": [L.term("3")], "variables": ["x"], "constraints": 0, "hints": [L.term("x")],
                      "clear_denominators": 1}, "hole_type"),
    ("quadratic_least_root", {"var": "v", "roots": [L.term("1")], "excluded": True}, "hole_value"),
    ("subst_decide", {"defs": 0}, "hole_value"),
    ("handshake", {"hyps": -1}, "hole_type"),
    ("no_such_recipe", {}, "unknown_recipe"),
])
def test_recipe_rejects_a_bad_hole(name, holes, code):
    with pytest.raises(L.LeanBuildError) as e:
        L.recipe(name, **holes)
    assert e.value.code == code


def test_recipe_holes_render_in_lean_precedence():
    lines = L.recipe("quadratic_least_root", var="v", roots=[L.neg(L.term("3")), L.term("5")], excluded=True)
    assert lines[2] == "have h3 : (v + 3) * (v - 5) = 0 := by linear_combination h1"
    sos = L.recipe("extremum_sos", witness=[L.neg(L.term("4"))], variables=["x"], constraints=0,
                   hints=[L.binop(L.term("2"), "*", L.ident("x"))], clear_denominators=False)
    assert sos == ["refine ⟨⟨-4, by norm_num⟩, ?_⟩", "rintro v ⟨x, rfl⟩", "nlinarith [sq_nonneg (2 * x)]"]
    assert L.recipe("injective_collapse", inj=1, eq=4)[0] == "have h5 := h1 h4"


def test_every_recipe_states_why_and_types_every_hole():
    kinds = {"h", "nat", "int", "bool", "term", "terms", "terms0", "names", "names0", "name"}
    for r in L.RECIPES.values():
        assert r.why.strip(), r.name
        assert all(isinstance(h, L.Hole) and h.kind in kinds and h.doc for h in r.holes), r.name
