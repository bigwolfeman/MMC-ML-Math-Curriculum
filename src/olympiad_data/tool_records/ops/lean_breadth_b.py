"""Lean ops of the verified-goal breadth bands 76-79, the "Asked" sibling stages (Spec 03 stage building, W-VB76).

The sibling questions of `generators/verified_goal_siblings.py` write their data in prose (`p has coefficients
(ascending powers) 0,-2,-1,1`, `M=-2,0;0,1 (rows)`, `p=(1/2,1/2)`) with no `$…$` span, so the ops read question
numbers (`nN`), bracket structures (`dN`) and prose values or functions (`eN`). Each op checks every number its
statement assumes (`op_arg_type`), computes the value or verdict from the question by its own route, and refuses a
guess that names another value (`value_disagrees`) or another outcome (`verdict_disagrees`), so a false statement
never reaches the kernel.

| op | stage | statement |
|---|---|---|
| `b76_exp_poly_derivative` | 76.9 | `deriv (fun x : ℝ => C * Real.exp (p x)) x₀ = ?1`, p the binder of the written coefficients, `p x₀ = 0` a hypothesis |
| `b76_affine_fixed_point` | 76.11 | `∀ n : ℕ, x n - ?1 = a ^ n * (x₀ - ?1)` for the sequence x with `x 0 = x₀` and `x (n + 1) = a * x n + b` |
| `b76_flow_classes` | 76.13 | `deriv g e₁ ⋈ 0 ∧ deriv g e₂ ⋈ 0` (`< 0` stable, `0 <` unstable, `= 0` inconclusive), g the binder of the written coefficients |
| `b76_matrix_recurrence` | 76.14 | `x t = ![?1, ?2]` for `x : ℕ → Fin 2 → ℤ` with `x 0 = x₀` and `x (k + 1) = M.mulVec (x k)` |
| `b76_logistic_coefficient` | 76.15 | `(fun t : ℝ => K / (1 + ?1 * Real.exp (-(r * t)))) 0 = P₀` |
| `b76_fixed_point_and_flow` | 76.16 | the 76.11 statement of the map, `∧` the 76.13 sign conditions of the flow |
| `b77_newton_step_or_zero` | 77.11 | `deriv f x₀ ≠ 0 ∧ x₀ - f x₀ / deriv f x₀ = ?1`, or `deriv f x₀ = 0` (label `zero_derivative`) |
| `b77_condition_number_or_undefined` | 77.14 | `f x ≠ 0 ∧ \\|x * deriv f x / f x\\| = ?1`, or `f x = 0` (label `undefined`) |
| `b78_cross_entropy_bits` | 78.10 | `-∑ i, p i * Real.logb 2 (q i) = ?1`, p and q written in place (each is used once) |

Reused, not redefined (STYLE §5.6): 78.10's entropy questions take `lean_linalg.entropy_bits`, which refuses a wrong
guess (`_disagree`).

Why these statements. A written coefficient list is the polynomial with every coefficient in place, ascending, as
the question lists it (`0 - 2 * x - 1 * x ^ 2 + 1 * x ^ 3`: a step the question writes stays, N-58); its derivative
is proved by the `HasDerivAt` chain of the written terms, then `.congr_deriv (by ring)` to the derivative's normal
form. A recurrence the question writes is a sequence binder with its two defining hypotheses, as a Mathlib user
states one; the fixed point is the value v for which every x n − v is aⁿ(x₀ − v), the identity the recurrence and
its initial value prove by induction, and `u` takes the closed-form sequence as the witness. That statement reads
x₀, which the question gives and the fixed point does not depend on (the question says so), so the given reaches the
statement without a claim the question does not make. The flow class is the sign of g' at each equilibrium, the
rule the question states (`inconclusive when g'=0`).
"""
from __future__ import annotations

from fractions import Fraction

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops.lean import (
    LANE_TYPED,
    NO_BINDERS,
    REL,
    LeanBuilt,
    LeanOpError,
    Lit,
    Term,
    _h,
    _Hole,
    _lean_op,
    _one,
    _statement,
    number_term,
)
from olympiad_data.tool_records.ops.lean_calculus import _exact, _polynomial, _prose
from olympiad_data.tool_records.ops.lean_closure_a import _disagree, _expect, _guess, _lit
from olympiad_data.tool_records.ops.lean_linalg import _logb_powers, _log2_exact, _vector
from olympiad_data.tool_records.ops.lean_proof import check_decided, prop_statement, refuse_holes, signed_ints

_U_EQ = "  intro v1 h\n  exact h.symm.trans t"


# ---------------------------------------------------------------- shared helpers

def _at(v) -> str:
    """A rational in argument position: `3`, `(-3)`, `(3 / 4)`."""
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 and v >= 0 else f"({_lit(v)})"


def _numbers(op: str, args) -> list:
    """The signed rational each `nN` reference writes (a fraction p/q of the question is two references)."""
    return [Fraction(number_term(a).text) for a in args]


def _fraction(op: str, nums: list, what: str) -> Fraction:
    """One rational from its one (an integer) or two (p, q of `p/q`) question numbers."""
    if len(nums) == 1:
        return nums[0]
    if len(nums) == 2 and nums[1] > 0 and nums[1].denominator == 1 and nums[0].denominator == 1:
        return nums[0] / nums[1]
    raise LeanOpError("op_arg_type", f"{op}: {what} {nums} is not an integer or a fraction p/q")


def _ints_of(op: str, nums: list, what: str) -> list:
    if any(v.denominator != 1 for v in nums):
        raise LeanOpError("op_arg_type", f"{op}: {what} {[str(v) for v in nums]} are not integers")
    return [int(v) for v in nums]


def _eval(coeffs: list, x) -> Fraction:
    return sum(Fraction(c) * Fraction(x) ** k for k, c in enumerate(coeffs))


def _deriv_coeffs(coeffs: list) -> list:
    return [k * c for k, c in enumerate(coeffs)][1:]


def _mono(k: int) -> str:
    return "" if k == 0 else ("x" if k == 1 else f"x ^ {k}")


def _poly_written(coeffs: list) -> str:
    """The polynomial of an ascending coefficient list with every coefficient written in place (N-58):
    `0 - 2 * x - 1 * x ^ 2 + 1 * x ^ 3`."""
    out = _lit(coeffs[0])
    for k, c in enumerate(coeffs[1:], start=1):
        out += f" {'-' if c < 0 else '+'} {_lit(abs(c))} * {_mono(k)}"
    return out


def _poly_normal(coeffs: list) -> str:
    """The normal form of a polynomial (zero terms dropped, `x` for 1·x): the derivative a chain is converted to."""
    out = ""
    for k, c in enumerate(coeffs):
        if c == 0:
            continue
        mag = abs(Fraction(c))
        body = _lit(mag) if k == 0 else (_mono(k) if mag == 1 else f"{_lit(mag)} * {_mono(k)}")
        out += (("-" if c < 0 else "") + body) if not out else f" {'-' if c < 0 else '+'} {body}"
    return out or "0"


def _poly_chain(coeffs: list) -> str:
    """The `HasDerivAt` term of the written polynomial at a point `x`, term by term as `_poly_written` writes it."""
    acc = f"(hasDerivAt_const x ({_lit(coeffs[0])} : ℝ))"
    for k, c in enumerate(coeffs[1:], start=1):
        base = "hasDerivAt_id x" if k == 1 else f"hasDerivAt_pow {k} x"
        acc = f"({acc}.{'sub' if c < 0 else 'add'} (({base}).const_mul {_lit(abs(c))}))"
    return acc


def _deriv_have(name: str, fn: str, h: int, coeffs: list) -> tuple:
    """The two proof lines `have hK : ∀ x : ℝ, HasDerivAt fn (p') x := fun x : ℝ =>` and the chain under it, for the
    binder `fn` whose defining hypothesis is `h<h>`."""
    return (f"have {name} : ∀ x : ℝ, HasDerivAt {fn} ({_poly_normal(_deriv_coeffs(coeffs))}) x := fun x : ℝ =>",
            f"  h{h} ▸ {_poly_chain(coeffs)}.congr_deriv (by ring)")


def _deriv_have_in_place(name: str, fn: str, deriv: str, chain: str) -> tuple:
    """`have hK : ∀ x : ℝ, HasDerivAt (fn) (deriv) x := fun x : ℝ =>` and the chain under it, for a function the
    statement writes in place (`fn` is its `fun x : ℝ => …` text): the chain's function is `fn` up to β and `id`."""
    return (f"have {name} : ∀ x : ℝ, HasDerivAt ({fn}) ({deriv}) x := fun x : ℝ =>", f"  {chain}.congr_deriv (by ring)")


def _poly_binder(binders, fn: str, coeffs: list):
    return binders.data(fn, "ℝ → ℝ").hyp(Term(f"{fn} = fun x : ℝ => {_poly_written(coeffs)}", REL))


# ---------------------------------------------------------------- 76.9: y'(x₀) for y = C·e^{p(x)}

@_lean_op("b76_exp_poly_derivative", ("e", "e", "n+"), LANE_TYPED, "ℝ",
          "y = C·e^{p(x)} with p the polynomial of the written coefficients: y' = C·p'(x)·e^{p(x)} by the chain rule "
          "(`HasDerivAt.exp`, `.const_mul`), and the stated p(x₀) = 0 makes e^{p(x₀)} = 1; p is a binder (it is "
          "used in the derivative and in the hypothesis p(x₀) = 0) (question words: y=C·e^p(x), p has coefficients "
          "(ascending powers), find y'(x0)); refs: the prose values C and x0, the coefficients, the x and the 0 of "
          "p(x)=0")
def _b76_exp_poly_derivative(args, value):
    op = "b76_exp_poly_derivative"
    c = _exact(op, _prose(op, args[0], "value", "C"))
    x0 = _exact(op, _prose(op, args[1], "value", "x0"))
    nums = _numbers(op, args[2:])
    coeffs, (xe, zero) = _ints_of(op, nums[:-2], "the coefficients"), nums[-2:]
    if len(coeffs) not in (3, 4) or coeffs[-1] == 0:
        raise LeanOpError("op_arg_type", f"{op}: {coeffs} is not a polynomial of degree 2 or 3")
    _expect(op, [xe, zero], [x0, 0], "the x0 and the 0 of p(x0)=0")
    if _eval(coeffs, x0) != 0:
        raise LeanOpError("op_arg_type", f"{op}: p({x0}) = {_eval(coeffs, x0)}, not the stated 0")
    want = c * _eval(_deriv_coeffs(coeffs), x0)
    _disagree(op, [want], _guess(op, value, 1))
    binders = _poly_binder(NO_BINDERS, "p", coeffs).hyp(Term(f"p {_at(x0)} = 0", REL))
    st = _statement("value", "eq", binders,
                    (f"deriv (fun x : ℝ => {_lit(c)} * Real.exp (p x)) {_at(x0)} = ", _h(1)), _one(value), "ℝ")
    proof = _deriv_have("h3", "p", 1, coeffs) + (f"rw [((h3 {_at(x0)}).exp.const_mul {_at(c)}).deriv, h2]", "norm_num")
    u = "  intro v1 h\n  exact (h _ rfl (by norm_num)).symm.trans (t _ rfl (by norm_num))"
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 76.11, 76.16: the fixed point of x ↦ a·x + b

def _affine_map(op: str, nums: list) -> tuple:
    """(a, b, x₀) of `x_(n+1)=(a)x_n+(b), with x_0=x₀ … x*=(a)x*+(b)`: the numbers are the 1 of n+1, a (one or two
    numbers), b, the 0 of x_0, x₀, then a and b again."""
    if len(nums) not in (7, 9):
        raise LeanOpError("op_arg_type", f"{op}: {len(nums)} numbers do not write x_(n+1)=(a)x_n+(b), x_0, x*=(a)x*+(b)")
    w = (len(nums) - 5) // 2  # the numbers a takes
    one, a_nums, b, zero, x0 = nums[0], nums[1:1 + w], nums[1 + w], nums[2 + w], nums[3 + w]
    a2, b2 = nums[4 + w:4 + 2 * w], nums[4 + 2 * w]
    _expect(op, [one, zero], [1, 0], "the 1 of x_(n+1) and the 0 of x_0")
    if a2 != a_nums or b2 != b:
        raise LeanOpError("op_arg_type", f"{op}: the map x*=({a2})x*+({b2}) is not the recurrence's ({a_nums}, {b})")
    a = _fraction(op, a_nums, "a")
    if a == 1:
        raise LeanOpError("op_arg_type", f"{op}: a = 1 has no single fixed point")
    return a, b, x0


def _affine_binders(binders, a, b, x0):
    """`(x : ℕ → ℝ) (hK : x 0 = x₀) (hK+1 : ∀ n : ℕ, x (n + 1) = a * x n + b)`."""
    step = f"{_lit(a)} * x n {'-' if b < 0 else '+'} {_lit(abs(b))}"
    return (binders.data("x", "ℕ → ℝ").hyp(Term(f"x 0 = {_lit(x0)}", REL))
            .hyp(Term(f"∀ n : ℕ, x (n + 1) = {step}", REL)))


def _affine_parts(a, x0) -> tuple:
    """`∀ n : ℕ, x n - ?1 = a ^ n * (x₀ - ?1)`."""
    return ("∀ n : ℕ, x n - ", _Hole(1, True), f" = {_at(a)} ^ n * ({_lit(x0)} - ", _Hole(1, True), ")")


def _affine_induction(a, h0: int, h1: int, ih: int, indent: str = "") -> list:
    """The induction proof of `x n - v = aⁿ(x₀ - v)` for a goal `∀ n` already introduced as `n`."""
    return [f"{indent}induction n with", f"{indent}| zero => rw [h{h0}]; norm_num",
            f"{indent}| succ k h{ih} => rw [h{h1} k, pow_succ]; linear_combination {_at(a)} * h{ih}"]


def _affine_witness(a, x0) -> str:
    """The closed-form sequence v + aⁿ(x₀ − v) and the proofs of its two hypotheses, as arguments of `h`."""
    return (f"(fun n : ℕ => ?(1) + {_at(a)} ^ n * ({_lit(x0)} - ?(1))) (by norm_num) "
            "(fun n : ℕ => by rw [pow_succ]; ring)")


@_lean_op("b76_affine_fixed_point", ("n+",), LANE_TYPED, "ℝ",
          "the fixed point x* = b/(1 − a) of x ↦ a·x + b (a ≠ 1), stated through the recurrence the question writes: "
          "the sequence binder x with `x 0 = x₀` and `x (n + 1) = a * x n + b` satisfies x n − x* = aⁿ(x₀ − x*) for "
          "every n (induction, `linear_combination`), and `u` evaluates that identity at n = 1 on the closed-form "
          "sequence (question words: a recurrence x_(n+1)=(a)x_n+(b), with x_0, a fixed point x* satisfying "
          "x*=(a)x*+(b), find x*); refs: every number of the recurrence and of the fixed-point equation")
def _b76_affine_fixed_point(args, value):
    op = "b76_affine_fixed_point"
    a, b, x0 = _affine_map(op, _numbers(op, args))
    _disagree(op, [b / (1 - a)], _guess(op, value, 1))
    binders = _affine_binders(NO_BINDERS, a, b, x0)
    st = _statement("value", "eq", binders, _affine_parts(a, x0), _one(value), "ℝ")
    proof = ["intro n"] + _affine_induction(a, 1, 2, 3)
    u = f"  intro v1 h\n  have h3 := h {_affine_witness(a, x0)} 1\n  simp only [pow_one] at h3\n  linarith"
    return LeanBuilt(st, tuple(proof), uniqueness_proof=u)


# ---------------------------------------------------------------- 76.13, 76.16: the class of each equilibrium of x' = g(x)

_STABLE, _UNSTABLE, _INCONCLUSIVE = "stable", "unstable", "inconclusive"


def _sign_text(cls: str, at: str) -> str:
    """The sign condition of g' at an equilibrium the class names (STYLE §6.1: the question's rule)."""
    return {_STABLE: f"deriv g {at} < 0", _UNSTABLE: f"0 < deriv g {at}", _INCONCLUSIVE: f"deriv g {at} = 0"}[cls]


def _class_of(slope) -> str:
    return _STABLE if slope < 0 else (_UNSTABLE if slope > 0 else _INCONCLUSIVE)


def _flow(op: str, coeffs: list, equilibria: list) -> list:
    """The class of each stated equilibrium, after checking that g vanishes there."""
    for e in equilibria:
        if _eval(coeffs, e) != 0:
            raise LeanOpError("op_arg_type", f"{op}: g({e}) = {_eval(coeffs, e)}: {e} is not an equilibrium")
    if len(set(equilibria)) != len(equilibria):
        raise LeanOpError("op_arg_type", f"{op}: the equilibria {equilibria} repeat")
    return [_class_of(_eval(_deriv_coeffs(coeffs), e)) for e in equilibria]


def _flow_refute(binder_args: str) -> tuple:
    """`¬ <another class pattern>` from `t`: the two conjunctions differ in the sign of g' at one equilibrium."""
    return ("intro h", f"have h5 := h {binder_args}", f"have h6 := t {binder_args}",
            "linarith [h5.1, h5.2, h6.1, h6.2]")


# The four class patterns the stage draws: the kept template states a double root and a simple root, so one class is
# `inconclusive` (measured over seeds 1-400: 64, 52, 50, 48 draws); any other pattern is `verdict_undecided`.
_FLOW_OUTCOMES = tuple(f"{a}, {b}" for a, b in ((_STABLE, _INCONCLUSIVE), (_INCONCLUSIVE, _STABLE),
                                                (_INCONCLUSIVE, _UNSTABLE), (_UNSTABLE, _INCONCLUSIVE)))


@_lean_op("b76_flow_classes", ("n", "n+"), LANE_TYPED, "",
          "the class of each equilibrium e of x' = g(x) by the sign of g'(e), the rule the question states: stable "
          "when g'(e) < 0, unstable when g'(e) > 0, inconclusive when g'(e) = 0; g is the binder of the written "
          "coefficients, g' its `HasDerivAt` chain, and each other class pattern is refuted by `linarith` on the "
          "sign at one equilibrium (question words: a 1-D flow x'=g(x), g with coefficients (ascending powers), "
          "equilibria, classify each, in the order given, as stable, unstable or inconclusive by the sign of g' "
          "there); refs: the 1 of 1-D, the four coefficients, the two equilibria, the 0 of g(equilibrium)=0 and of "
          "g'=0", kind="verdict")
def _b76_flow_classes(args, outcome, value):
    op = "b76_flow_classes"
    refuse_holes(op, value)
    (one,) = signed_ints(op, args[:1])
    nums = _ints_of(op, _numbers(op, args[1:]), "the coefficients, equilibria and zeros")
    if len(nums) != 8:
        raise LeanOpError("op_arg_type", f"{op}: {len(nums)} numbers, not 4 coefficients, 2 equilibria and two 0s")
    coeffs, equilibria, zeros = nums[:4], nums[4:6], nums[6:]
    _expect(op, [one] + zeros, [1, 0, 0], "the 1 of 1-D and the 0s of g(equilibrium)=0 and g'=0")
    classes = _flow(op, coeffs, equilibria)
    decided = ", ".join(classes)
    check_decided(op, outcome, decided if decided in _FLOW_OUTCOMES else None, _FLOW_OUTCOMES,
                  f"g' = {_deriv_coeffs(coeffs)} at {equilibria}")
    binders = _poly_binder(NO_BINDERS, "g", coeffs)
    at = [_at(e) for e in equilibria]

    def pattern(label: str):
        cls = label.split(", ")
        return prop_statement(" ∧ ".join(_sign_text(k, p) for k, p in zip(cls, at)), binders)

    proof = _deriv_have("h2", "g", 1, coeffs) + (f"rw [(h2 {at[0]}).deriv, (h2 {at[1]}).deriv]", "norm_num")
    others = tuple((k, pattern(k)) for k in _FLOW_OUTCOMES if k != outcome)
    return LeanBuilt(pattern(outcome), proof, others=others, refutes=tuple((k, _flow_refute("_ rfl")) for k, _ in others))


# ---------------------------------------------------------------- 76.14: x_t = M^t x_0

@_lean_op("b76_matrix_recurrence", ("n+",), LANE_TYPED, "ℤ ; ℤ",
          "the t-th term of x_(k+1) = M·x_k with x_0 given: the sequence binder `x : ℕ → Fin 2 → ℤ` with its two "
          "defining hypotheses; induction gives x k = (M ^ k).mulVec x₀ (`pow_succ'`, `Matrix.mulVec_mulVec`), and the "
          "kernel evaluates the matrix power (question words: a 2-vector evolves by x_(k+1)=M·x_k with M (rows), "
          "x_0, find x_t as a list [first, second]); refs: the 2 of 2-vector, the 1 of k+1, M's four entries, the 0 "
          "of x_0, x_0's two entries, t")
def _b76_matrix_recurrence(args, value):
    op = "b76_matrix_recurrence"
    nums = signed_ints(op, args)
    if len(nums) != 10:
        raise LeanOpError("op_arg_type", f"{op}: {len(nums)} numbers do not write a 2-vector recurrence")
    two, one, m11, m12, m21, m22, zero, v1, v2, t = nums
    _expect(op, [two, one, zero], [2, 1, 0], "the 2 of 2-vector, the 1 of k+1 and the 0 of x_0")
    if t < 1:
        raise LeanOpError("op_arg_type", f"{op}: the step {t} is not positive")
    m = [[m11, m12], [m21, m22]]
    x = [v1, v2]
    for _ in range(t):
        x = [m[0][0] * x[0] + m[0][1] * x[1], m[1][0] * x[0] + m[1][1] * x[1]]
    _disagree(op, [Fraction(x[0]), Fraction(x[1])], _guess(op, value, 2))
    mat = f"(!![{m11}, {m12}; {m21}, {m22}] : Matrix (Fin 2) (Fin 2) ℤ)"
    binders = (NO_BINDERS.data("x", "ℕ → Fin 2 → ℤ").hyp(Term(f"x 0 = ![{v1}, {v2}]", REL))
               .hyp(Term(f"∀ k : ℕ, x (k + 1) = {mat}.mulVec (x k)", REL)))
    st = _statement("value", "eqs", binders, (f"x {t} = ![", _h(1), ", ", _h(2), "]"), _one(value), "ℤ ; ℤ")
    proof = (f"have h3 : ∀ k : ℕ, x k = ({mat} ^ k).mulVec ![{v1}, {v2}] := fun k : ℕ => by",
             "  induction k with", "  | zero => rw [h1, pow_zero, Matrix.one_mulVec]",
             "  | succ k h4 => rw [h2, h4, pow_succ', Matrix.mulVec_mulVec]",
             f"exact (h3 {t}).trans (by decide +kernel)")
    witness = f"(fun k : ℕ => ({mat} ^ k).mulVec ![{v1}, {v2}]) (by simp) (fun k : ℕ => by rw [pow_succ', Matrix.mulVec_mulVec])"
    u = (f"  intro v1 v2 h\n  have h3 := (h {witness}).symm.trans (t {witness})\n"
         "  exact ⟨by simpa using congrFun h3 0, by simpa using congrFun h3 1⟩")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 76.15: the constant C of the logistic curve

@_lean_op("b76_logistic_coefficient", ("n+",), LANE_TYPED, "ℝ",
          "the logistic curve P(t) = K/(1 + C·e^{−rt}) at t = 0 is K/(1 + C), so P(0) = P₀ gives C = K/P₀ − 1; the "
          "curve is written in place (it is used once) with C the hole, and `u` clears the denominator (a zero "
          "denominator makes K/0 = 0, not P₀) (question words: a population follows P(t)=K/(1+C·e^(-rt)) with r, K, "
          "P(0), find C); refs: the 1 of 1+C, r (one or two numbers), K, the 0 of P(0), P₀")
def _b76_logistic_coefficient(args, value):
    op = "b76_logistic_coefficient"
    nums = _numbers(op, args)
    if len(nums) not in (5, 6):
        raise LeanOpError("op_arg_type", f"{op}: {len(nums)} numbers do not write P(t)=K/(1+C·e^(-rt)), r, K, P(0)")
    one, r, (k, zero, p0) = nums[0], _fraction(op, nums[1:-3], "r"), nums[-3:]
    _expect(op, [one, zero], [1, 0], "the 1 of 1+C and the 0 of P(0)")
    if k <= 0 or p0 <= 0 or r <= 0:
        raise LeanOpError("op_arg_type", f"{op}: K = {k}, P(0) = {p0} and r = {r} must be positive")
    _disagree(op, [k / p0 - 1], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"(fun t : ℝ => {_lit(k)} / (1 + ", _Hole(1, True), f" * Real.exp (-({_lit(r)} * t)))) 0 = "
                     f"{_lit(p0)}",), _one(value), "ℝ")
    u = ("  intro v1 h\n  norm_num at h\n  rcases eq_or_ne (1 + v1) 0 with h2 | h2\n  · rw [h2] at h\n    norm_num at h\n"
         "  · field_simp at h\n    linarith")
    return LeanBuilt(st, ("norm_num",), uniqueness_proof=u)


# ---------------------------------------------------------------- 76.16: the map's fixed point and the flow's classes

_FIXED_FLOW = ("$0, stable, unstable", "$0, unstable, stable")


@_lean_op("b76_fixed_point_and_flow", ("n+",), LANE_TYPED, "ℝ",
          "two separate objects in one statement: the fixed point of the map x ↦ a·x + b (the 76.11 statement: "
          "x n − x* = aⁿ(x₀ − x*) for the sequence the map and x_0 define) and the class of each equilibrium of "
          "x' = g(x) by the sign of g' (the 76.13 rule); the other class pattern is refuted by `linarith` on the sign "
          "at the first equilibrium (question words: a flow x'=g(x), g with coefficients (ascending powers), "
          "equilibria, a separate map x_(n+1)=(a)x_n+(b), with x_0, find the map's fixed point x*, and classify each "
          "of the flow's equilibria, in the order given, as stable, unstable or inconclusive by the sign of g' "
          "there); refs: every number of the flow, the map and the fixed-point equation", kind="verdict")
def _b76_fixed_point_and_flow(args, outcome, value):
    op = "b76_fixed_point_and_flow"
    nums = _numbers(op, args)
    flow = _ints_of(op, nums[:6], "the coefficients, equilibria and the 0 of g(equilibrium)=0")
    coeffs, equilibria, zero = flow[:3], flow[3:5], flow[5]
    _expect(op, [zero], [0], "the 0 of g(equilibrium)=0")
    a, b, x0 = _affine_map(op, nums[6:])
    classes = _flow(op, coeffs, equilibria)
    decided = "$0, " + ", ".join(classes)
    check_decided(op, outcome, decided if decided in _FIXED_FLOW else None, _FIXED_FLOW,
                  f"g' = {_deriv_coeffs(coeffs)} at {equilibria}")
    _disagree(op, [b / (1 - a)], _guess(op, value, 1))
    binders = _affine_binders(_poly_binder(NO_BINDERS, "g", coeffs), a, b, x0)
    at = [_at(e) for e in equilibria]

    def pattern(label: str, vals):
        # the classes first: the answer weight of a pattern sits on its holes and on the first run where it parts
        # from the other outcome (`pattern_diff`), so the sign at the first equilibrium must come before the holes
        signs = " ∧ ".join(_sign_text(k, p) for k, p in zip(label.split(", ")[1:], at))
        return _statement("value", "eq", binders, (f"{signs} ∧ ",) + _affine_parts(a, x0), vals, "ℝ")

    # both signs in one rewrite, then the closed form: the record stays under the 512-token budget (L91)
    proof = list(_deriv_have("h4", "g", 1, coeffs))
    proof += [f"rw [(h4 {at[0]}).deriv, (h4 {at[1]}).deriv]", "refine ⟨by norm_num, by norm_num, fun n : ℕ => ?_⟩"]
    proof += _affine_induction(a, 2, 3, 5)
    seq = _affine_witness(a, x0)
    u = f"  intro v1 h\n  have h4 := (h _ rfl {seq}).2.2 1\n  simp only [pow_one] at h4\n  linarith"
    other = next(k for k in _FIXED_FLOW if k != outcome)
    refute = ("rintro ⟨v1, h⟩", f"have h5 := (h _ rfl {seq}).1", f"have h6 := (t _ rfl {seq}).1", "linarith")
    return LeanBuilt(pattern(outcome, value), tuple(proof), uniqueness_proof=u,
                     others=((other, pattern(other, [Lit("0")])),), refutes=((other, refute),))


# ---------------------------------------------------------------- 77.11: one Newton step, or a zero derivative

_ZERO_DERIVATIVE = "zero_derivative"


def _square_minus(op: str, atom) -> int:
    """N of the prose function `f(x)=x²−N` (N > 0)."""
    fn = _prose(op, atom, "function", "f")
    var, poly = _polynomial(op, fn)
    co = [Fraction(int(c.p), int(c.q)) for c in reversed(poly.all_coeffs())]
    if var != "x" or len(co) != 3 or co[2] != 1 or co[1] != 0 or co[0] >= 0 or co[0].denominator != 1:
        raise LeanOpError("op_arg_type", f"{op}: {fn.text!r} is not x²−N with an integer N > 0")
    return int(-co[0])




@_lean_op("b77_newton_step_or_zero", ("e", "n+"), LANE_TYPED, "ℝ",
          "one Newton step x₁ = x₀ − f(x₀)/f'(x₀) for f(x) = x² − N, stated with `deriv f` and the gate f'(x₀) ≠ 0 "
          "the question asks first; at f'(x₀) = 0 the step is undefined and the statement is `deriv f x₀ = 0` (label "
          "`zero_derivative`); f is written in place in both outcomes, so the two statements have one binder shape "
          "(none) and part at `≠` / `=` after `deriv f x₀`, where the verdict weight lands (W-VB72 72.18; a binder in "
          "one outcome only parts them at the signature) (question words: decide "
          "whether f′(x₀)=0, if so give zero_derivative, if not give the one Newton step x₁); refs: the prose function "
          "f(x)=x²−N, N, x₀ (one or two numbers), the 0 of f′(x₀)=0", kind="verdict")
def _b77_newton_step_or_zero(args, outcome, value):
    op = "b77_newton_step_or_zero"
    n = _square_minus(op, args[0])
    nums = _numbers(op, args[1:])
    if len(nums) not in (3, 4) or nums[0] != n:
        raise LeanOpError("op_arg_type", f"{op}: the numbers {[str(v) for v in nums]} are not N, x₀ and the 0 of f′(x₀)=0")
    x0, zero = _fraction(op, nums[1:-1], "x₀"), nums[-1]
    _expect(op, [zero], [0], "the 0 of f′(x₀)=0")
    check_decided(op, outcome, _ZERO_DERIVATIVE if x0 == 0 else LS.VALUE_OUTCOME,
                  (LS.VALUE_OUTCOME, _ZERO_DERIVATIVE), f"f′({x0}) = {2 * x0}")
    f = f"(fun x : ℝ => x ^ 2 - {n})"
    at = _at(x0)
    # f in place in both outcomes: one binder shape, so they part at `=` / `≠` (the math), not at the signature
    zero_st = prop_statement(f"deriv {f} {at} = 0")

    def step(vals):
        return _statement("value", "eq", NO_BINDERS,
                          (f"deriv {f} {at} ≠ 0 ∧ {_lit(x0)} - {f} {at} / deriv {f} {at} = ", _h(1)), vals, "ℝ")

    if outcome == _ZERO_DERIVATIVE:
        refute = ("rintro ⟨v1, h⟩", "exact h.1 t")
        return LeanBuilt(zero_st, (f"exact ((hasDerivAt_pow 2 ({at} : ℝ)).sub_const {n}).deriv.trans (by norm_num)",),
                         others=((LS.VALUE_OUTCOME, step([Lit("0")])),), refutes=((LS.VALUE_OUTCOME, refute),))
    _disagree(op, [x0 - (x0 * x0 - n) / (2 * x0)], _guess(op, value, 1))
    proof = _deriv_have_in_place("h1", f[1:-1], "2 * x", f"((hasDerivAt_pow 2 x).sub_const {n})") + \
        (f"rw [(h1 {at}).deriv]", "norm_num")
    u = "  intro v1 h\n  exact h.2.symm.trans t.2"
    refute = ("intro h", "exact t.1 h")
    return LeanBuilt(step(value), proof, uniqueness_proof=u, others=((_ZERO_DERIVATIVE, zero_st),),
                     refutes=((_ZERO_DERIVATIVE, refute),))


# ---------------------------------------------------------------- 77.14: the condition number |x f'(x)/f(x)|, or undefined

_UNDEFINED = "undefined"


@_lean_op("b77_condition_number_or_undefined", ("n+",), LANE_TYPED, "ℝ",
          "the relative condition number κ = |x·f'(x)/f(x)| of the polynomial of the written coefficients (`deriv f` "
          "by its `HasDerivAt` chain), defined when f(x) ≠ 0; at f(x) = 0 the statement is `f x = 0` (label "
          "`undefined`); f is written in place in both outcomes, so the two statements have one binder shape (none) and "
          "part at `=` / `≠` after `f x`, where the verdict weight lands (question words: f has coefficients (ascending degree) c₀..c₃, decide whether "
          "the condition number κ=|x·f′(x)/f(x)| is defined, if not give undefined, if so give κ); refs: c₀, c₁, c₂, "
          "c₃, x", kind="verdict")
def _b77_condition_number_or_undefined(args, outcome, value):
    op = "b77_condition_number_or_undefined"
    nums = _numbers(op, args)
    if len(nums) != 5:  # 77.14 writes an integer x (seeds 1-400)
        raise LeanOpError("op_arg_type", f"{op}: {len(nums)} numbers do not write c₀..c₃ and an integer x")
    coeffs, x = _ints_of(op, nums[:4], "the coefficients"), _fraction(op, nums[4:], "x")
    fx = _eval(coeffs, x)
    check_decided(op, outcome, _UNDEFINED if fx == 0 else LS.VALUE_OUTCOME, (LS.VALUE_OUTCOME, _UNDEFINED),
                  f"f({x}) = {fx}")
    fn = f"fun x : ℝ => {_poly_written(coeffs)}"
    f = f"({fn})"
    at = _at(x)
    # f in place in both outcomes: one binder shape, so they part at `=` / `≠` (the math), not at the signature
    undefined = prop_statement(f"{f} {at} = 0")

    def kappa(vals):
        return _statement("value", "eq", NO_BINDERS,
                          (f"{f} {at} ≠ 0 ∧ |{_lit(x)} * deriv {f} {at} / {f} {at}| = ", _h(1)), vals, "ℝ")

    if outcome == _UNDEFINED:
        refute = ("rintro ⟨v1, h⟩", "exact h.1 t")
        return LeanBuilt(undefined, ("norm_num",), others=((LS.VALUE_OUTCOME, kappa([Lit("0")])),),
                         refutes=((LS.VALUE_OUTCOME, refute),))
    _disagree(op, [abs(x * _eval(_deriv_coeffs(coeffs), x) / fx)], _guess(op, value, 1))
    proof = _deriv_have_in_place("h1", fn, _poly_normal(_deriv_coeffs(coeffs)), _poly_chain(coeffs)) + \
        (f"rw [(h1 {at}).deriv]", "norm_num [abs_of_pos, abs_of_neg]")
    u = "  intro v1 h\n  exact h.2.symm.trans t.2"
    refute = ("intro h", "exact t.1 h")
    return LeanBuilt(kappa(value), proof, uniqueness_proof=u, others=((_UNDEFINED, undefined),),
                     refutes=((_UNDEFINED, refute),))


# ---------------------------------------------------------------- 78.10: the cross-entropy H(p, q) in bits, q dyadic

@_lean_op("b78_cross_entropy_bits", ("d", "d"), LANE_TYPED, "ℝ",
          "the cross-entropy H(p, q) = −Σ pᵢ log₂ qᵢ in bits (`Real.logb 2`) of a distribution p and a distribution q "
          "of powers of 2: each log₂ qᵢ is an integer (`Real.logb_inv`, `Real.logb_pow`), then `norm_num` adds the "
          "terms; p and q are each used once, so they are written in place (question words: p and q probability "
          "distributions, q dyadic, find the cross-entropy H(p,q)); refs: p, q")
def _b78_cross_entropy_bits(args, value):
    op = "b78_cross_entropy_bits"
    p, q = _vector(args[0]), _vector(args[1])
    if len(p) != len(q) or any(v <= 0 for v in p + q) or sum(p) != 1 or sum(q) != 1:
        raise LeanOpError("op_arg_type", f"{op}: p = {p} and q = {q} are not two distributions of one length with "
                                         "positive entries")
    exps = {y: _log2_exact(op, y) for y in q}
    if any(e >= 0 for e in exps.values()):
        raise LeanOpError("op_arg_type", f"{op}: q = {q} has an entry 1: every other entry would be 0")
    _disagree(op, [-sum(x * exps[y] for x, y in zip(p, q))], _guess(op, value, 1))
    n = len(p)
    vec = lambda xs: "(![" + ", ".join(_lit(v) for v in xs) + f"] : Fin {n} → ℝ)"  # noqa: E731
    st = _statement("value", "eq", NO_BINDERS, (f"-∑ i, {vec(p)} i * Real.logb 2 ({vec(q)} i) = ", _h(1)),
                    _one(value), "ℝ")
    return LeanBuilt(st, _logb_powers([(_lit(y), exps[y]) for y in dict.fromkeys(q)]), uniqueness_proof=_U_EQ)
