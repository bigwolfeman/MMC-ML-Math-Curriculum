"""W-56 (Spec 03 T-602): the op fixes the bands 5-6 migration needs.

- `solve_for` on an equation that is not polynomial in the unknown (6.10.4, 6.10.6) solves for a REAL
  unknown and proves the real solution is one value before it indexes `[0]` (DESIGN-GUIDE N-60): over
  the complex numbers `ℯ^(2y) = 5` has the solutions log(5)/2 + iπk, and `solve(...)[0]` printed
  `log(5)/2 + I*pi` for the DSL answer `ln(5)/2`.
- A polynomial equation keeps its plain symbol (every band 5 program is unchanged).

Every question is a live draw of the training path where one exists (`Drawer(1.0)`), checked first.
"""
from __future__ import annotations

import contextlib
import io

import pytest

from olympiad_data.tool_records.ops import compile as OC

from op_draws import op_lane

SOLVE = op_lane("6.10.6", "exp_eq_natural", "op: solve_for(m1, v1)")


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def run(body: str) -> str:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(body, "<record>", "exec"), {})  # noqa: S102  a compiled op program, no input
    return out.getvalue()


def test_solve_for_an_exponential_declares_a_real_unknown(drawer):
    d = drawer.draw_lane("6.10.6", "exp_eq_natural", 1)
    assert d.question == "Find the root of $2ℯ^(2y) = 10$?" and d.answer == "ln(5)/2"
    bodies = [c.filled.body for c in OC.fill_variants(SOLVE, d.question, d.answer)]
    assert len(bodies) == 2
    for body in bodies:
        assert "y = sympy.symbols('y', real=True)" in body.split("\n")
        assert run(body) == "log(5)/2\n"  # a plain symbol prints the complex root log(5)/2 + I*pi


def test_solve_for_a_power_with_the_unknown_in_the_exponent_is_real_too(drawer):
    d = drawer.draw_lane("6.10.4", "exp_eq_integer", 1)
    assert d.question == "Find the root of $3^y = 1/27$?"
    for c in OC.fill_variants(op_lane("6.10.4", "exp_eq_integer", "op: solve_for(m1, v1)"), d.question):
        assert "y = sympy.symbols('y', real=True)" in c.filled.body and run(c.filled.body) == "-3\n"


def test_solve_for_steps_aside_without_exactly_one_real_solution():
    with pytest.raises(OC.CompileError) as exc:  # ℯ^x = −5: no real solution, so `[0]` has nothing to take
        OC.fill_variants(SOLVE, "Solve $ℯ^x = −5$.")
    assert exc.value.code == "no_emitter" and "0 real solutions" in exc.value.detail


def test_solve_for_a_polynomial_equation_keeps_its_plain_symbol(drawer):
    d = drawer.draw_lane("5.2.1", "one_addsub_sm_x_minus", 1)
    lane = op_lane("5.2.1", "one_addsub_sm_x_minus", "op: solve_for(m1, v1)")
    for c in OC.fill_variants(lane, d.question):
        assert "real=True" not in c.filled.body and "x = sympy.symbols('x')" in c.filled.body


def test_solve_for_takes_the_unknown_from_its_own_one_letter_span(drawer):
    """5.8.x/6.13.x literal equations write the unknown in a span of its own ("... for $r$"); its letter index moves
    with the equation's letter count, so the lane names the span: `solve_for(m1, m2)`."""
    d = drawer.draw_lane("5.8.1", "literal_add_target_left", 1)
    assert d.question == "Find the root of $r + i = G$ for $r$?" and d.answer == "G − i"
    lane = op_lane("5.8.1", "literal_add_target_left", "type: lexpr", "op: solve_for(m1, m2)")
    bodies = [c.filled.body for c in OC.fill_variants(lane, d.question, d.answer)]
    assert bodies and all(b.endswith(", r)[0])") for b in bodies)
    assert {run(b) for b in bodies} == {"G - i\n"}
    with pytest.raises(OC.CompileError) as exc:  # a span that is not one letter is no unknown
        OC.fill_variants(lane, "Solve $r + i = G$ for $2r$.")
    assert exc.value.code == "no_emitter" and "not one letter" in exc.value.detail


COMPOSE = op_lane("6.14.1", "func_composition", "declare: functions=f,g", "op: compose_at(m1, m2, m3)")


def test_compose_at_puts_the_inner_value_into_the_outer_definition(drawer):
    d = drawer.draw_lane("6.14.1", "func_composition", 1)
    assert d.question == "Work out $f(x) = −5x − 1$, $g(x) = x + 5$, $f(g(2))$?" and d.answer == "−36"
    bodies = sorted(c.filled.body for c in OC.fill_variants(COMPOSE, d.question, d.answer))
    head = "import sympy\nx = sympy.symbols('x')\n"
    assert bodies == [head + "print((-5 * x - 1).subs(x, (x + 5).subs(x, 2)))",
                      head + "print(sympy.Lambda(x, -5 * x - 1)(sympy.Lambda(x, x + 5)(2)))"]
    assert {run(b) for b in bodies} == {"-36\n"}


def test_compose_at_follows_the_call_order_not_the_definition_order():
    q = "Work out $f(x) = 2x$, $g(x) = x + 3$, $g(f(5))$?"  # g(f(5)) = 13; f(g(5)) would be 16
    assert {run(c.filled.body) for c in OC.fill_variants(COMPOSE, q, "13")} == {"13\n"}


@pytest.mark.parametrize("q, why", [
    ("Work out $f(x) = 2x$, $g(x) = x + 3$, $f(f(5))$?", "does not apply each definition once"),
    ("Work out $f(x) = 2x$, $g(x) = x + 3$, $f(g(y))$?", "is not a number"),
    ("Work out $f(x) = 2x$, $g(x) = x + 3$, $f(5)$?", "is not one function applied to the other"),
])
def test_compose_at_steps_aside_off_its_shape(q, why):
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(COMPOSE, q)
    assert exc.value.code == "no_emitter" and why in exc.value.detail
