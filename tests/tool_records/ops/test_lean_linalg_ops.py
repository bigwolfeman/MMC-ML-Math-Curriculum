"""W-LA33: the Lean op lanes of bands 33 and 37 and the ops of `ops/lean_linalg.py`.

`fixtures/lean_linalg_pins.json` pins one real draw per (op line, outcome, lane) of the Lean lane blocks of
`band-33-linear-algebra/linear-algebra-2.md` and `band-37-ml-math/ml-math.md`: the first draw of seeds 1-400 that the
lane admits, or the lane's beside record (33.12). Each pin holds the question, the guess, the record body, the
theorems checked beside `t` and the answer marks (`ignored/spec03/w-la33/tools/mkpins.py` writes the file). The
AFTER admission kernel-checks every admitted body on the 3070; the linter kernel-checks the beside bodies.

The other tests pin what the ops compute:

- a value op refuses a guess that is not its value (`value_disagrees`), and a verdict op refuses the other verdict
  (`verdict_disagrees`);
- an op refuses an instance its statement does not describe (`op_arg_type`) before it writes a statement;
- the oracle: on real draws, each op accepts the value `sympy` computes by its own route (`Matrix.eigenvals`,
  `Matrix.GramSchmidt`, `Matrix.rank`, `Matrix.is_positive_definite`, `sympy.log`, `sympy.diff`, ...), so the op's
  arithmetic and sympy's agree.
"""
from __future__ import annotations

import json
import re
from fractions import Fraction
from pathlib import Path

import pytest
import sympy

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_linalg_pins.json").read_text())
FILES = ["band-33-linear-algebra/linear-algebra-2.md", "band-37-ml-math/ml-math.md"]
MINE = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__.endswith("lean_linalg"))


@pytest.fixture(scope="module")
def fam():
    return F.load_family([F.TRACES / f for f in FILES])


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def _lane(fam, stage, lane):
    block = fam.blocks[(stage, lane)]["lean"]
    assert block.is_op_lane, f"{stage} {lane} is not an op lane"
    return block


def _emit(fam, pin, guess=None):
    lane = _lane(fam, pin["stage"], pin["lane"])
    return lane, E.emit(lane, pin["question"], pin["guess"] if guess is None else guess,
                        LS.DrawKey(pin["stage"], pin["lane"], pin["seed"]))


def _id(p):
    return f"{p['stage']}-{p['lane']}-{p['outcome']}-s{p['seed']}"


# ---------------------------------------------------------------- pins

@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_every_op_line_writes_its_pinned_record(fam, pin):
    lane, em = _emit(fam, pin)
    assert lane.op_lines[em.filled.bind_index].text == pin["op_line"]
    assert (em.kind, em.outcome) == (pin["kind"], pin["outcome"])
    assert em.body == pin["body"]
    extra, names = E.check_theorems(lane, em)
    assert (extra, list(names)) == (pin["checks"], pin["names"])
    marks = LL.answer_marks(lane, em, pin["question"])
    assert (marks.rule, [em.body[a:b] for a, b in marks.spans]) == (pin["rule"], pin["spans"])


def test_the_pins_cover_every_op_line_and_every_outcome(fam):
    """Every op line of every Lean lane block has a pin, and every pattern or label outcome of a lane has one."""
    lines = {(b.header["stage"], b.header["lane"], o.text) for by in fam.blocks.values() for b in by.values()
             if b.get("tool") == "lean" for o in b.op_lines}
    pinned = {(p["stage"], _lane(fam, p["stage"], p["lane"]).header["lane"], p["op_line"]) for p in PINS}
    assert pinned == lines
    for (stage, lane), by in fam.blocks.items():
        block = by.get("lean")
        if block is None or not any(p["stage"] == stage and p["lane"] == lane for p in PINS):
            continue
        outcomes = set(LS.pattern_outcomes(block)) | set(block.label_outcomes())
        if outcomes:
            assert {p["outcome"] for p in PINS if (p["stage"], p["lane"]) == (stage, lane)} == outcomes, (stage, lane)


def test_the_module_registers_every_op_a_pin_uses():
    used = {re.match(r"(?:.* => )?(\w+)\(", p["op_line"]).group(1) for p in PINS}
    assert used == set(MINE)


# ---------------------------------------------------------------- refusals of a wrong guess

def _bump(num: str) -> str:
    """A number of a guess plus one, in the same notation (lowest terms, U+2212)."""
    v = Fraction(num.replace("−", "-")) + 1
    text = str(abs(v.numerator)) + ("" if v.denominator == 1 else f"/{v.denominator}")
    return ("−" if v < 0 else "") + text


def _wrong(guess: str) -> str:
    """The guess with its last number raised by one (`yes,det=−2` → `yes,det=−1`, `[[1,4],[2,2]]` → `[[1,4],[2,3]]`,
    `rank=1, eig={−4, 0}` → `rank=1, eig={−4, 1}`)."""
    m = list(re.finditer(r"−?\d+(?:/\d+)?", guess))[-1]
    return guess[:m.start()] + _bump(m.group()) + guess[m.end():]


@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_an_op_refuses_a_guess_that_is_not_its_value(fam, pin):
    if not LS.has_holes(_lane(fam, pin["stage"], pin["lane"]), pin["outcome"]):
        pytest.skip("a plain label has no value")
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_wrong(pin["guess"]))
    assert exc.value.code == "value_disagrees", exc.value.detail


_FLIP = {"yes": "no", "no": "yes", "basis": "not_basis", "not_basis": "basis"}


def _flipped(pin) -> str:
    """The guess with the other verdict: `yes,…` ↔ `no,…`; 33.2 `basis,dim=2` ↔ `not_basis,dim=1`; the values kept
    (a pattern) so only the verdict is wrong."""
    head, _, rest = pin["guess"].partition(",")
    if pin["stage"] == "33.2":
        return {"basis,dim=2": "not_basis,dim=1", "not_basis,dim=1": "basis,dim=2"}[pin["guess"]]
    if pin["stage"] == "33.5":  # the two patterns name their vectors differently
        rest = rest.replace("Av=", "r=") if head == "yes" else rest.replace("r=", "Av=")
    if pin["stage"] == "33.6":
        rest = rest.replace("AP=", "R=") if head == "yes" else rest.replace("R=", "AP=")
    if pin["stage"] == "33.1":
        rest = rest.replace("det=", "k=") if head == "yes" else rest.replace("k=", "det=")
    return f"{_FLIP[head]},{rest}"


@pytest.mark.parametrize("pin", [p for p in PINS if p["outcome"] != LS.VALUE_OUTCOME], ids=_id)
def test_a_verdict_op_refuses_the_other_verdict(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_flipped(pin))
    assert exc.value.code == "verdict_disagrees", exc.value.detail


# ---------------------------------------------------------------- refusals of an instance

def _build(op, question, refs, outcome=None, value=()):
    atoms = T.transcribe(question)
    args = [atoms.ref(r) for r in refs]
    lits = [LL.Lit(v) for v in value]
    o = LL.LEAN_OPS[op]
    return o.build(args, outcome, lits) if outcome is not None else o.build(args, lits)


@pytest.mark.parametrize("op,question,refs,outcome,value,match", [
    # 33.1: a zero c1 writes no c2 = k • c1
    ("independence_witness", "Are the vectors c1 c2 linearly independent? Data: c1=[0,0], c2=[1,2].", ("d1", "d2"),
     "no,k=$0", ("1",), "c1 is the zero vector"),
    # 33.2: two zero vectors span {0}; one zero vector is no span of two parallel nonzero vectors
    ("basis_dimension", "Do c1 c2 form a basis of ℝ²? Give the dimension of their span. Data: c1=[0,0], c2=[0,0].",
     ("d1", "d2"), "not_basis,dim=1", (), "both vectors are zero"),
    ("basis_dimension", "Do c1 c2 form a basis of ℝ²? Give the dimension of their span. Data: c1=[0,0], c2=[1,2].",
     ("d1", "d2"), "not_basis,dim=1", (), "a zero vector"),
    # 33.7: a zero u spans no line
    ("vector_projection", "Compute the orthogonal projection of v onto u. Data: u=[0,0], v=[1,2].", ("d1", "d2"), None,
     ("![0, 0]",), "spans no line"),
    # 33.9: a zero column leaves x̂ free; two columns are not the op's shape
    ("normal_equation_solution", "Solve the least-squares normal equations for x̂. Data: A=[[0],[0],[0]], b=[1,2,3].",
     ("d1", "d2"), None, ("0",), "AᵀA = 0"),
    ("normal_equation_solution", "Solve the least-squares normal equations for x̂. Data: A=[[1,0],[0,1],[1,1]], "
     "b=[1,2,3].", ("d1", "d2"), None, ("0",), "one column"),
    # 33.10: the op decides over ℤ
    ("quadratic_form_value", "Compute the quadratic form xᵀAx. Data: A=[[1/2,0],[0,1]], x=[1,1].", ("d1", "d2"), None,
     ("1",), "integer entries"),
    # 37.2: a label that is not an index of p
    ("cross_entropy_bits", "Compute the cross-entropy −log₂ of the label probability. Data: p=(1/2,1/2), label=2.",
     ("d1", "n5"), None, ("1",), "not an index"),
    # 37.5: the op states 3 samples of 2 features with n = 3
    ("covariance_matrix", "Compute the 2×2 covariance matrix (÷n). Data: data=[[1,2],[3,4],[5,6]], n=2.",
     ("d1", "n9"), None, ("!![0, 0; 0, 0]",), "3 rows of 2 features"),
    # 37.7: xs and ys must have n entries
    ("least_squares_line", "Fit y=mx+c by least squares. Data: xs=[1,2,3], ys=[2,0], n=3.", ("d1", "d2", "n6"), None,
     ("0", "0"), "n = 3, but"),
    # 33.3: a singular basis has no coordinates
    ("basis_coordinates", "Find the coordinates of x in the basis given by the columns of B. Data: B=[[1,2],[2,4]], "
     "x=[1,2].", ("d1", "d2"), None, ("![1, 0]",), "not a basis"),
    # 33.4: x² − 2 has no rational roots; (x − 1)² has one root
    ("matrix_eigenvalues", "Find the eigenvalues of A. Data: A=[[0,1],[2,0]].", ("d1",), None, ("{1, 2}",),
     "no two distinct rational roots"),
    ("matrix_eigenvalues", "Find the eigenvalues of A. Data: A=[[1,0],[0,1]].", ("d1",), None, ("{1, 1}",),
     "no two distinct rational roots"),
    # 33.6: P has no inverse; D is not diagonal
    ("diagonalization_check", "Verify the claimed diagonalization A=PDP⁻¹. Data: A=[[1,0],[0,1]], P=[[1,2],[2,4]], "
     "D=[[1,0],[0,1]].", ("d1", "d2", "d3"), "yes,AP=[[$0,$1],[$2,$3]]", ("1", "2", "2", "4"), "no inverse"),
    ("diagonalization_check", "Verify the claimed diagonalization A=PDP⁻¹. Data: A=[[1,0],[0,1]], P=[[1,0],[0,1]], "
     "D=[[1,1],[0,1]].", ("d1", "d2", "d3"), "yes,AP=[[$0,$1],[$2,$3]]", ("1", "0", "0", "1"), "not diagonal"),
    # 33.8: Gram-Schmidt of a zero first vector
    ("gram_schmidt_pair", "Orthogonalize v2 against u1 (Gram-Schmidt). Data: u1=[0,0], v2=[1,2].", ("d1", "d2"), None,
     ("!![0, 0; 1, 2]",), "zero vector"),
    # 33.11: a matrix that is not symmetric
    ("positive_definite_minors", "Is A positive definite? (symmetric 2×2) Data: A=[[2,1],[0,2]].", ("d1",),
     "yes,m=($0,$1)", ("2", "4"), "not symmetric"),
    # 33.12 (beside): A = 0 has rank 0
    ("rank_and_eigenvalues", "Find the rank of A and the eigenvalues of A. Data: A=[[0,0],[0,0]].", ("d1",), None,
     ("0", "{0}"), "rank 0"),
    # 37.2: a label probability that is not a power of 2
    ("cross_entropy_bits", "Compute the cross-entropy −log₂ of the label probability. Data: p=(1/3,2/3), label=0.",
     ("d1", "n5"), None, ("2",), "not a power of 2"),
    # 37.3: p does not sum to 1
    ("entropy_bits", "Compute the entropy H(p) in bits. Data: p=(1/2,1/4).", ("d1",), None, ("1",), "not a distribution"),
    # 37.4: p and q of different lengths
    ("kl_divergence_bits", "Compute the KL divergence D(p‖q) in bits. Data: p=(1/2,1/2), q=(1/4,1/4,1/2).",
     ("d1", "d2"), None, ("0",), "entries"),
])
def test_an_op_refuses_an_instance_its_statement_does_not_describe(op, question, refs, outcome, value, match):
    with pytest.raises(LL.LeanOpError, match=match) as exc:
        _build(op, question, refs, outcome, value)
    assert exc.value.code == "op_arg_type", exc.value


def test_the_least_squares_line_refuses_one_x_value():
    """37.7's edge lane: every x equal, so no line is the fit (the lane is `none`; the op refuses it too)."""
    with pytest.raises(LL.LeanOpError) as exc:
        _build("least_squares_line", "Fit y=mx+c by least squares. Data: xs=[1,1,1], ys=[2,0,3], n=3.",
               ("d1", "d2", "n7"), None, ("0", "0"))
    assert exc.value.code == "op_arg_type"


# ---------------------------------------------------------------- the oracle: sympy by another route

def _q(x) -> str:
    """A sympy rational as the Lean literal the lane reads (`-7 / 2`)."""
    x = sympy.Rational(x)
    return str(x.p) if x.q == 1 else f"{x.p} / {x.q}"


def _mat_of(atom) -> sympy.Matrix:
    return sympy.Matrix(sympy.sympify(atom.text.replace("−", "-")))


def _vec_of(atom) -> sympy.Matrix:
    return sympy.Matrix(sympy.sympify(atom.text.replace("−", "-").replace("(", "[").replace(")", "]")))


def _sympy_value(stage: str, atoms, question: str):
    """(op, refs, outcome, hole texts) of the sympy route for a draw."""
    d = lambda k: atoms.ref(f"d{k}")  # noqa: E731
    if stage == "33.3":
        c = _mat_of(d(1)).solve(_vec_of(d(2)))
        return "basis_coordinates", ("d1", "d2"), None, ("![" + ", ".join(_q(x) for x in c) + "]",)
    if stage in ("33.4", "33.13", "33.14"):
        ev = sorted(_mat_of(d(1)).eigenvals())
        return "matrix_eigenvalues", ("d1",), None, ("{" + ", ".join(_q(x) for x in ev) + "}",)
    if stage == "33.7":
        u, v = _vec_of(d(1)), _vec_of(d(2))
        p = (u.dot(v) / u.dot(u)) * u
        return "vector_projection", ("d1", "d2"), None, ("![" + ", ".join(_q(x) for x in p) + "]",)
    if stage == "33.8":
        g = sympy.GramSchmidt([_vec_of(d(1)), _vec_of(d(2))])
        rows = "; ".join(", ".join(_q(x) for x in r) for r in g)
        return "gram_schmidt_pair", ("d1", "d2"), None, (f"!![{rows}]",)
    if stage in ("33.9", "37.8"):
        a, b = _mat_of(d(1)), _vec_of(d(2))
        x = (a.T * a).solve(a.T * b)
        return "normal_equation_solution", ("d1", "d2"), None, (_q(x[0]),)
    if stage == "33.10":
        a, x = _mat_of(d(1)), _vec_of(d(2))
        return "quadratic_form_value", ("d1", "d2"), None, (_q((x.T * a * x)[0]),)
    if stage == "33.11":
        a = _mat_of(d(1))
        label = "yes" if a.is_positive_definite else "no"
        return "positive_definite_minors", ("d1",), f"{label},m=($0,$1)", (_q(a[0, 0]), _q(a.det()))
    if stage == "37.5":
        x = _mat_of(d(1))
        mu = sympy.Matrix([[sum(x[:, j]) / x.rows for j in range(x.cols)]])
        c = sum(((x[k, :] - mu).T * (x[k, :] - mu) for k in range(x.rows)), sympy.zeros(2, 2)) / x.rows
        rows = "; ".join(", ".join(_q(c[i, j]) for j in range(2)) for i in range(2))
        return "covariance_matrix", ("d1", "n9"), None, (f"!![{rows}]",)
    if stage == "37.7":
        xs, ys = list(_vec_of(d(1))), list(_vec_of(d(2)))
        m, c = sympy.symbols("m c")
        err = sum((y - (m * x + c)) ** 2 for x, y in zip(xs, ys))
        sol = sympy.solve([sympy.diff(err, m), sympy.diff(err, c)], [m, c], dict=True)[0]
        n = "n7" if len(xs) == 3 else "n9"
        return "least_squares_line", ("d1", "d2", n), None, (_q(sol[m]), _q(sol[c]))
    if stage == "37.3":
        p = list(_vec_of(d(1)))
        return "entropy_bits", ("d1",), None, (_q(sympy.nsimplify(-sum(x * sympy.log(x, 2) for x in p))),)
    if stage == "37.4":
        p, q = list(_vec_of(d(1))), list(_vec_of(d(2)))
        kl = sympy.nsimplify(sympy.simplify(sum(x * sympy.log(x / y, 2) for x, y in zip(p, q))))
        return "kl_divergence_bits", ("d1", "d2"), None, (_q(kl),)
    if stage == "37.9":
        w0, x0, y0 = (atoms.ref(f"n{k}").value for k in (1, 2, 3))
        w = sympy.Symbol("w")
        return "squared_loss_derivative", ("n1", "n2", "n3"), None, (_q(sympy.diff((w * x0 - y0) ** 2, w).subs(w, w0)),)
    raise KeyError(stage)


ORACLE = [("33.3", "stage33_change_basis"), ("33.4", "stage33_eigenvalues"), ("33.7", "stage33_projection"),
          ("33.8", "stage33_gram_schmidt"), ("33.9", "stage33_least_squares"), ("33.10", "stage33_quadratic_form"),
          ("33.11", "stage33_positive_definite"), ("33.13", "stage33_symmetric_eigenvalues"),
          ("33.14", "stage33_rational_eigenvalues"), ("37.3", "stage37_entropy"), ("37.4", "stage37_kl_divergence"),
          ("37.5", "stage37_covariance_matrix"), ("37.7", "stage37_linear_regression"),
          ("37.8", "stage37_least_squares_matrix"), ("37.9", "stage37_loss_gradient")]


@pytest.mark.parametrize("stage,lane", ORACLE)
def test_each_op_accepts_the_value_sympy_computes(drawer, fam, stage, lane):
    """On the first 40 admitted draws of seeds 1-400, the op builds its statement for sympy's value (it would raise
    `value_disagrees` otherwise), and the statement holds the same numbers as the record of the DSL guess."""
    from olympiad_data.tool_records import admission as A

    block = _lane(fam, stage, lane)
    checked = 0
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, lane, seed)
        if dr is None or A.predicate_hit(block, dr) is not None:
            continue
        atoms = T.transcribe(dr.question)
        op, refs, outcome, holes = _sympy_value(stage, atoms, dr.question)
        built = _build(op, dr.question, refs, outcome, holes)
        em = E.emit(block, dr.question, E.guess_of(dr.answer), LS.DrawKey(stage, lane, seed))
        assert built.statement.body(list(built.proof)) == em.body, (stage, seed)
        checked += 1
        if checked == 40:
            break
    assert checked == 40


@pytest.mark.parametrize("stage,lane,outcome_of", [
    ("33.1", "stage33_linear_independence", lambda a: "yes" if a.rank() == 2 else "no"),
    ("33.2", "stage33_basis_dimension", lambda a: "basis" if a.rank() == 2 else "not_basis"),
])
def test_each_verdict_agrees_with_sympy_rank(drawer, fam, stage, lane, outcome_of):
    """33.1 and 33.2: the op's verdict (the record's outcome) is sympy's rank of the matrix with rows c1, c2."""
    for seed in range(1, 401):
        dr = drawer.draw_lane(stage, lane, seed)
        if dr is None:
            continue
        atoms = T.transcribe(dr.question)
        a = sympy.Matrix([list(_vec_of(atoms.ref("d1"))), list(_vec_of(atoms.ref("d2")))])
        em = E.emit(_lane(fam, stage, lane), dr.question, E.guess_of(dr.answer), LS.DrawKey(stage, lane, seed))
        assert em.outcome.split(",")[0] == outcome_of(a), (seed, dr.question)


def test_each_eigenvector_and_diagonalization_verdict_agrees_with_sympy(drawer, fam):
    """33.5: yes iff v ≠ 0 and A v = λ v; 33.6: yes iff A = P D P⁻¹, by sympy's inverse."""
    for stage, lane in (("33.5", "stage33_eigenvector"), ("33.6", "stage33_diagonalization")):
        block = _lane(fam, stage, lane)
        from olympiad_data.tool_records import admission as A

        for seed in range(1, 401):
            dr = drawer.draw_lane(stage, lane, seed)
            if dr is None or A.predicate_hit(block, dr) is not None:
                continue
            atoms = T.transcribe(dr.question)
            if stage == "33.5":
                a, v, lam = _mat_of(atoms.ref("d1")), _vec_of(atoms.ref("d2")), atoms.ref("n5").value
                want = "yes" if v != sympy.zeros(2, 1) and a * v == lam * v else "no"
            else:
                a, p, dd = (_mat_of(atoms.ref(f"d{k}")) for k in (1, 2, 3))
                want = "yes" if a == p * dd * p.inv() else "no"
            em = E.emit(block, dr.question, E.guess_of(dr.answer), LS.DrawKey(stage, lane, seed))
            assert em.outcome.split(",")[0] == want, (stage, seed, dr.question)


def test_every_exclude_drops_its_frame_and_keeps_more_than_half(drawer, fam):
    """Each `exclude:` (Lean and Python blocks of both files) fires on at least one draw of seeds 1-400 and on fewer
    than half of them (L66), and every draw it drops opens with the frame it names (`Solve this` or `Compute this`),
    whose question names the topic and not what to compute."""
    from olympiad_data.tool_records import admission as A

    # a lane block has an `exclude:` exactly when its coverage row OF THE SAME TOOL says what it excludes (a dual lane,
    # Maintainer ruling 6: 32.9, 32.12 and 33.2-33.14 hold a Lean and a Python block, each checked on its own)
    noted = {(k, t) for k, by in fam.coverage_rows.items() for t, r in by.items() if r.note.startswith("excluded:")}
    excluding = {(k, t) for k, by in fam.blocks.items() for t, b in by.items() if b.list("exclude")}
    assert noted == excluding, (sorted(noted - excluding), sorted(excluding - noted))
    for (stage, lane), by in sorted(fam.blocks.items()):
        for block in by.values():
            if not block.list("exclude"):
                continue
            dropped = kept = 0
            for seed in range(1, 401):
                dr = drawer.draw_lane(stage, lane, seed)
                if dr is None:
                    continue
                if A.predicate_hit(block, dr) is not None:
                    dropped += 1
                    assert re.match(r"(Solve|Compute) this ", dr.question), (stage, lane, seed, dr.question)
                else:
                    kept += 1
            assert 0 < dropped < kept, (stage, lane, block.get("tool"), dropped, kept)


def test_a_zero_vector_is_no_eigenvector(fam):
    """33.5 v = 0 (3 draws of seeds 1-400, e.g. seed 73): the op decides `no` with residual 0 and refutes
    `HasEigenvector` by its nonzero condition, comparing the entries of v with 0 (`rfl` did not close `![0, 0] = 0`
    on seeds 73, 164 and 170; the AFTER admission kernel-checks the fixed body)."""
    question = "Is v an eigenvector of A for eigenvalue λ? Use the stated data: A=[[1,0],[2,2]], λ=1, v=[0,0]."
    lane = _lane(fam, "33.5", "stage33_eigenvector")
    em = E.emit(lane, question, "no,r=[0,0]", LS.DrawKey("33.5", "stage33_eigenvector", 73))
    assert em.outcome == "no,r=[$0,$1]"
    assert "refine ⟨fun h3 => (Module.End.hasEigenvector_iff.1 h3).2 (by ext i; fin_cases i <;> simp), ?_⟩" in em.body
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane, question, "yes,Av=[0,0]", LS.DrawKey("33.5", "stage33_eigenvector", 73))
    assert exc.value.code == "verdict_disagrees"


def _statement_span(body: str) -> tuple:
    """The character range of the proposition of `theorem t`: after its last top-level ` : `, before ` := by`."""
    start, stop = body.index("theorem t"), body.index(" := by")
    depth, colon = 0, None
    for k in range(start, stop):
        ch = body[k]
        if ch in "([{⟨":
            depth += 1
        elif ch in ")]}⟩":
            depth -= 1
        elif ch == ":" and depth == 0 and body[k - 1] == " " and body[k + 1] == " ":
            colon = k
    assert colon is not None, body[:200]
    return colon + 2, stop


@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_every_answer_mark_lies_in_the_statement(fam, pin):
    """R-1: the answer weight sits on the value or verdict inside the theorem statement, never on the binder list.
    33.6 bound D only in its `no` branch, so the two verdicts first parted at the binders and the verdict weight fell
    on the `:` of `(A P : Matrix ...)` (all 361 admitted 33.6 rows of seeds 1-400)."""
    lane, em = _emit(fam, pin)
    lo, hi = _statement_span(em.body)
    spans = LL.answer_marks(lane, em, pin["question"]).spans
    assert spans and all(lo <= a and b <= hi for a, b in spans), (spans, (lo, hi), em.body[:240])
