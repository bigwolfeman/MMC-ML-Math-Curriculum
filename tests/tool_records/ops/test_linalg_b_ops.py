"""W-API2: the band 32-33 Python ops of `ops/linalg_b.py` (maintainer ruling 6, 2026-11-06: sympy.Matrix in Python).

- Parity: every emitter of every op prints the same text as the op's reference, on `OPS_PARITY_N` seeded questions
  (default 60; the gate runs 1,000); every emitter applies to some input; the generator varies its inputs.
- Shapes: each op writes at least one program shape per emitter (`api_surface.program_shape`).
- Real draws: the Python block of each dual lane compiles real draws (seeds 1-400, the first 30 its key picks for
  Python and its predicates keep) into programs that admission's own judge accepts, every variant.
- Each reference agrees with a value worked by hand (N-54), and every emitter prints it.
- Each refusal is named.
- Falsification: an emitter with a real mistake and a wrong reference each fail parity.
"""
from __future__ import annotations

import os
import random
from pathlib import Path

import pytest

from olympiad_data.tool_records import admission as A
from olympiad_data.tool_records import api_surface as API
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import linalg_b  # noqa: F401  (the module under test)
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane
from test_parity import diversity_bar, parity_failures, parity_run

N_INPUTS = int(os.environ.get("OPS_PARITY_N", "60"))
TRACES = Path(__file__).resolve().parents[3] / "docs/specs/02-track-b-curriculum-and-rl/traces"
FILES = [TRACES / "band-33-linear-algebra/linear-algebra-2.md", TRACES / "band-32-linear-algebra/linear-algebra-1-rank.md"]
MINE = sorted(op.name for op in R.all_ops() if op.module == "linalg_b")
LANES = [("33.2", "stage33_basis_dimension"), ("33.3", "stage33_change_basis"), ("33.4", "stage33_eigenvalues"),
         ("33.4", "stage33_eigenvalues_edge"), ("33.7", "stage33_projection"), ("33.8", "stage33_gram_schmidt"),
         ("33.9", "stage33_least_squares"), ("33.10", "stage33_quadratic_form"),
         ("33.13", "stage33_symmetric_eigenvalues"), ("33.14", "stage33_rational_eigenvalues"),
         ("32.9", "stage32_rank_nullity"), ("32.12", "stage32_linear_assembly")]


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def fam():
    return F.load_family(FILES)


def reference(op_name: str, question: str, op_line: str) -> str:
    """The op's reference oracle on a question, through the transcriber (the path parity takes)."""
    atoms = TR.transcribe(question)
    args = [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in LS.parse_op_line(op_line).refs()]
    return R.lookup(op_name).reference(*args)


def test_the_module_registers_its_ops():
    assert MINE == ["basis_coordinates", "basis_dimension", "det_rank", "eigenvalue_list", "gram_schmidt_pair",
                    "least_squares_one_column", "quadratic_form_value", "rank_nullity_columns", "vector_projection"]
    assert [len(R.lookup(n).python_emitters) for n in MINE] == [2, 3, 3, 3, 3, 4, 2, 4, 3]


def test_the_stages_are_dual():
    """Ruling 6: the band 32-33 hosts may hold a Python block beside the Lean block (STYLE §6.1)."""
    for stage in ("32.9", "32.12", *(f"33.{i}" for i in range(1, 16))):
        assert LS.dual_allowed(stage), stage
    for stage in ("32.5", "32.6", "32.13", "33.16", "37.1"):
        assert not LS.dual_allowed(stage), stage


@pytest.mark.parametrize("name", MINE)
def test_every_emitter_prints_the_same_and_the_reference(ex, name):
    op = R.lookup(name)
    failures, seen, _, n_questions = parity_run(op, ex, N_INPUTS)
    assert failures == [], failures[:3]
    assert max(seen) == len(op.python_emitters), seen  # every emitter applied to some input
    assert n_questions >= diversity_bar(op, N_INPUTS), n_questions


@pytest.mark.parametrize("name", MINE)
def test_a_program_shape_per_emitter(name):
    op = R.lookup(name)
    rng = random.Random(f"{name}|shapes")
    shapes = set()
    for _ in range(30):
        c = R.case(op.parity(rng))
        for comp in OC.fill_variants(op_lane("x.1", "parity", f"op: {c.op_line}"), c.question):
            shapes.add(API.program_shape(comp.filled.body))
    assert len(shapes) >= len(op.python_emitters), shapes


@pytest.mark.parametrize("stage,lane", LANES)
def test_the_lane_block_admits_its_real_draws(ex, drawer, fam, stage, lane):
    block = fam.blocks[(stage, lane)]["python"]
    seeds = []
    for seed in range(1, 401):
        if LS.DrawKey(stage, lane, seed, True).tool() != "python":
            continue
        d = drawer.draw_lane(stage, lane, seed)
        if d is None or A.predicate_hit(block, d) is not None:
            continue
        seeds.append(seed)
        if len(seeds) == 30:
            break
    assert len(seeds) >= 20, seeds
    judged = judge_every_variant(drawer, ex, block, stage, lane, seeds)
    bad = [(j.seed, j.question, [v[1:] for v in j.variants if v[1] is not None]) for j in judged if not j.admitted]
    assert bad == [], bad[:3]


@pytest.mark.parametrize("op_name,question,op_line,want", [
    # tr = 6, det = 5: λ² − 6λ + 5 = (λ − 1)(λ − 5)
    ("eigenvalue_list", "Find the eigenvalues of A. Data: A=[[3,2],[2,3]].", "eigenvalue_list(d1)", "[1, 5]"),
    # [[1, 3/4], [3/4, 1]]: 1 ∓ 3/4
    ("eigenvalue_list", "Find the eigenvalues of A. Here A=[[1,3/4],[3/4,1]].", "eigenvalue_list(d1)", "[1/4, 7/4]"),
    # a row of integers beside a row with fractions (33.14; `compile._unify` types it List[Set[Rational]]):
    # tr = 7/6, det = 1/3, λ = (7/6 ∓ 1/6) / 2
    ("eigenvalue_list", "Find the eigenvalues of A. Here A=[[0,1],[−1/3,7/6]].", "eigenvalue_list(d1)", "[1/2, 2/3]"),
    # c2 = −3 c1: dependent, the span is a line
    ("basis_dimension", "Do c1, c2 form a basis of R²? Give the dimension of their span. Data: c1=[1,2], c2=[−3,−6].",
     "basis_dimension(d1, d2)", "('not_basis', 1)"),
    ("basis_dimension", "Do c1, c2 form a basis of R²? Give the dimension of their span. Data: c1=[1,2], c2=[0,1].",
     "basis_dimension(d1, d2)", "('basis', 2)"),
    # row 2 = 2 row 1: rank 1, nullity 3 − 1
    ("rank_nullity_columns", "Compute the rank and nullity of A (3 columns). Data: A=[[1,−2,3],[2,−4,6]].",
     "rank_nullity_columns(d1, n1)", "(1, 2)"),
    ("rank_nullity_columns", "Compute the rank and nullity of A (3 columns). Data: A=[[0,0,0],[0,0,0]].",
     "rank_nullity_columns(d1, n1)", "(0, 3)"),
    # det = 2·3 − (−4)(−1) = 2
    ("det_rank", "Assemble det and rank of A. Data: A=[[2,−4],[−1,3]].", "det_rank(d1)", "(2, 2)"),
    ("det_rank", "Assemble det and rank of A. Data: A=[[2,4],[1,2]].", "det_rank(d1)", "(0, 1)"),
    # B c = x: 1·c1 + 2·c2 = 5, 3·c1 + 4·c2 = 6 -> c = (−4, 9/2)
    ("basis_coordinates", "Find the coordinates of x in the basis given by the columns of B. Data: B=[[1,2],[3,4]], "
     "x=[5,6].", "basis_coordinates(d1, d2)", "Matrix([[-4], [9/2]])"),
    # u·v = 20, u·u = 41
    ("vector_projection", "Compute the orthogonal projection of v onto u. Data: u=[−5,−4], v=[−4,0].",
     "vector_projection(d1, d2)", "Matrix([[-100/41], [-80/41]])"),
    # v2 − (20/41) u1 = (−4 + 100/41, 80/41)
    ("gram_schmidt_pair", "Orthogonalize v2 against u1 (Gram-Schmidt). Data: u1=[−5,−4], v2=[−4,0].",
     "gram_schmidt_pair(d1, d2)", "Matrix([[-5, -4], [-64/41, 80/41]])"),
    # Aᵀb = 1 − 2 + 6 = 5, AᵀA = 3
    ("least_squares_one_column", "Solve the least-squares normal equations for x̂. Data: A=[[1],[1],[1]], b=[1,−2,6].",
     "least_squares_one_column(d1, d2)", "5/3"),
    # 1·1 + 2·(2·1·2) + 3·4 = 1 + 8 + 12
    ("quadratic_form_value", "Compute the quadratic form xᵀAx. Data: A=[[1,2],[2,3]], x=[1,2].",
     "quadratic_form_value(d1, d2)", "21"),
])
def test_references_agree_with_hand_values(ex, op_name, question, op_line, want):
    assert reference(op_name, question, op_line) == want
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("x.1", "t", f"op: {op_line}"), question)]
    assert [r.out for r in ex.run_many(bodies)] == [want + "\n"] * len(bodies)


def test_the_dependent_gram_schmidt_pair_steps_the_library_aside(ex):
    """v2 ∥ u1: `sympy.GramSchmidt` refuses a dependent list, so only the projection emitters write the program,
    and they print the zero second row."""
    q = "Orthogonalize v2 against u1 (Gram-Schmidt). Data: u1=[1,2], v2=[−2,−4]."
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("x.1", "t", "op: gram_schmidt_pair(d1, d2)"), q)]
    assert len(bodies) == 2 and not any("GramSchmidt" in b for b in bodies), bodies
    assert [r.out for r in ex.run_many(bodies)] == ["Matrix([[1, 2], [0, 0]])\n"] * 2


@pytest.mark.parametrize("question,op_line,code", [
    # the question's column count is not A's
    ("Compute the rank and nullity of A (4 columns). Data: A=[[1,2,3],[4,5,6]].", "rank_nullity_columns(d1, n1)",
     "no_emitter"),
    # det B = 0: the columns are not a basis
    ("Find the coordinates of x in the basis given by the columns of B. Data: B=[[1,2],[2,4]], x=[1,2].",
     "basis_coordinates(d1, d2)", "no_emitter"),
    # u = 0
    ("Compute the orthogonal projection of v onto u. Data: u=[0,0], v=[1,2].", "vector_projection(d1, d2)",
     "no_emitter"),
    # A is not one column
    ("Solve the least-squares normal equations for x̂. Data: A=[[1,2],[3,4]], b=[1,2].",
     "least_squares_one_column(d1, d2)", "no_emitter"),
    # a 3x3 matrix
    ("Find the eigenvalues of A. Data: A=[[1,0,0],[0,2,0],[0,0,3]].", "eigenvalue_list(d1)", "no_emitter"),
])
def test_refusals_are_named(question, op_line, code):
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(op_lane("x.1", "t", f"op: {op_line}"), question)
    assert exc.value.code == code, exc.value


def test_a_repeated_eigenvalue_steps_the_dict_keys_aside():
    """`eigenvals()` keys drop a multiplicity: on a repeated eigenvalue only the multiset emitters apply."""
    q = "Find the eigenvalues of A. Data: A=[[2,1],[0,2]]."
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("x.1", "t", "op: eigenvalue_list(d1)"), q)]
    assert len(bodies) == 2 and all("multiple=True" in b for b in bodies), bodies


def _variant(base: str, name: str, emitters: tuple, ref=None) -> R.Op:
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, emitters, good.comparator, good.why, good.words, parity,
                ref or good.reference, module="linalg_b_test")


def test_parity_catches_a_nullity_from_the_transpose(ex):
    """Falsification: `len(A.T.nullspace())` is the left null space, 2 − rank, not 3 − rank."""
    def wrong(A, n):
        src, _ = linalg_b._rn_matrix(A, n)
        return R.Prog((f"A = sympy.Matrix({src})",), "(A.rank(), len(A.T.nullspace()))", consumed=(n.py,))
    try:
        R.register(lambda: _variant("rank_nullity_columns", "rank_nullity_columns_broken",
                                    R.lookup("rank_nullity_columns").python_emitters + (R.Emitter("Aᵀ", wrong),)))
        failures, _, _ = parity_failures(R.lookup("rank_nullity_columns_broken"), ex, n=40)
        assert any("emitters disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("rank_nullity_columns_broken")


def test_parity_catches_a_wrong_reference(ex):
    """Falsification of the oracle: the projection of u onto v instead of v onto u."""
    def wrong(u, v):
        return linalg_b._vp_reference(v, u)
    try:
        R.register(lambda: _variant("vector_projection", "vector_projection_wrong_ref",
                                    R.lookup("vector_projection").python_emitters, ref=wrong))
        failures, _, _ = parity_failures(R.lookup("vector_projection_wrong_ref"), ex, n=40)
        assert any("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("vector_projection_wrong_ref")
