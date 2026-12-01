"""N-45: the op compiler folds no-op steps (`x * 1`, `x + 0`, `x - 0`, `x ** 1`, `1 ** k`, `x // 1`, `x / 1`) that a
question's 0 or 1 leaves in an emitter's general form, once, for every emitter (`tool_records.noop_steps`, S3-PC T-309).
A fold never drops another question number, never leaves a bare printed value and never leaves a double sign; a
variant it cannot fold honestly steps aside. The Vieta emitter of `poly_from_roots` is not applicable to a root 0.
"""
from __future__ import annotations

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R

from op_draws import op_lane


ROOTS_0 = "Construct the monic quadratic in $y$ with roots $0$ and $−6$."  # 6.19.2 vieta_root_transform: 28 real draws of seeds 1-400 hold a root 0 (S3-PC real_static)


def test_a_substituted_0_is_folded_out_and_counts_as_consumed():
    """`(y - 0) * (y + 6)` was shipped (S3-3A ship.md); the compiler folds the no-op step once for every emitter,
    and the folded 0 is consumed, so L30 grounding still holds."""
    lane = op_lane("6.19.2", "vieta", "type: expr", "read: $0 = 0 => $0", "op: poly_from_roots(v1, m2, m3)")
    compiled = OC.fill_variants(lane, ROOTS_0)
    assert [c.filled.body for c in compiled] == ["import sympy\ny = sympy.symbols('y')\nprint(sympy.expand(y * (y + 6)))"]
    assert compiled[0].consumed == frozenset({"0"})
    E.python_checks(compiled[0].filled, ROOTS_0, lane.wording() | set(compiled[0].consumed))  # L30 holds


def test_the_vieta_emitter_is_not_applicable_to_a_root_0():
    """Vieta's `n ** 2 - (6 + 0) * n + 6 * 0`: `6 * 0` no longer depends on the root 6 (N-45). The emitter steps
    aside; the expand variant serves the question."""
    lane = op_lane("6.19.2", "vieta", "op: poly_from_roots(v1, m2, m3)")
    keys = [c.keys for _, c in OC._variants(lane, ROOTS_0)[1]]
    assert keys == [("poly_from_roots/expand((v - r1)(v - r2))",)], keys
    q = "Construct the monic quadratic in $n$ with roots $6$ and $2$."
    assert len(OC.fill_variants(lane, q)) == 2  # no 0: both shapes


def test_a_step_the_question_writes_is_kept():
    """4.1 writes `10^{1}`: the `** 1` is the question's own operation and stays."""
    lane = op_lane("4.1", "decimal_place_value", "type: int", "op: digit_at(n1, n2, n3)")
    bodies = [c.filled.body for c in OC.fill_variants(lane, "What is $185.730$ $10^{1}$?")]
    assert len(bodies) == 2 and all("(10) ** 1) % 10)" in b for b in bodies), bodies


def test_a_fold_that_leaves_a_bare_value_drops_the_variant():
    """5.1.1 `4x` at x = 1: inline substitution writes `print(4 * 1)`, and the fold leaves `print(4)`, the answer
    written down. That variant is dropped; `subs` serves the question. At x = 3 both variants stay."""
    lane = op_lane("5.1.1", "sub_linear_sm", "type: int", "op: eval_at(m1, m2)")
    keys = lambda q: [c.keys for _, c in OC._variants(lane, q)[1]]
    assert keys("Work out $4x$, $x = 1$?") == [("eval_at/subs",)]
    assert keys("Work out $4x$, $x = 3$?") == [("eval_at/subs",), ("eval_at/inline substitution",)]


def test_a_fold_never_leaves_a_double_sign():
    """Roots −1 and −4: the printer writes r1 r2 as `- 1 * -4`; folding `1 *` must give `+ 4`, not `- -4` (N-38)."""
    lane = op_lane("6.19.2", "vieta", "op: poly_from_roots(v1, m2, m3)")
    bodies = [c.filled.body for c in OC.fill_variants(lane, "Construct the monic quadratic in $t$ with roots $−1$ and $−4$.")]
    assert bodies[1] == "import sympy\nt = sympy.symbols('t')\nprint(t ** 2 - (-1 - 4) * t + 4)", bodies
    assert all(R.program_problems(b) == [] for b in bodies)


def test_a_fold_that_drops_a_question_number_drops_the_variant():
    """`14y^2 + 51y - 337` at y = 1: inline substitution writes `14 * 1 ** 2 + 51 * 1 - 337`; folding the 1s drops
    the exponent 2, which then no longer reaches the program. That variant steps aside; `subs` serves."""
    lane = op_lane("5.1.3", "sub_quad_sm_general", "type: int", "op: eval_at(m1, m2)")
    keys = [c.keys for _, c in OC._variants(lane, "Evaluate $14y^2 + 51y − 337$, $y = 1$?")[1]]
    assert keys == [("eval_at/subs",)], keys


def test_inline_substitution_is_not_applicable_to_a_value_0():
    """5.1.1 `3x` at x = 0 (the largest real-draw N-45 group, 779 draws at seeds 1-400): written in, `3 * 0` no longer
    depends on the 3. The inline emitter steps aside; `subs` writes the substitution the question asks for."""
    lane = op_lane("5.1.1", "sub_linear_sm", "type: int", "op: eval_at(m1, m2)")
    got = [(c.keys, b) for b, c in OC._variants(lane, "Find $3x$, $x = 0$?")[1]]
    assert got == [(("eval_at/subs",), "import sympy\nx = sympy.symbols('x')\nprint((3 * x).subs(x, 0))")], got
