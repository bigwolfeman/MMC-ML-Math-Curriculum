"""End-to-end: engine ledgers driven into the project's Trace DSL builder.

These are the three worked examples the engine ships with — chain-rule
derivative, by-parts integral, Taylor expansion with remainder — each built
into a REAL validated Trace exactly as a stage builder would do it."""

from olympiad_data.generators.trace_dsl import Trace
from olympiad_data.symbolic import (
    E, ONE, TWO, ZERO,
    add, antiderivative_ledger, derivative, derivative_ledger, eval_at, exp,
    fun, mul, num, pow_, render, taylor_ledger, var,
)

x = var("x")


def _contents(steps):
    return [s.content for s in steps]


class TestChainRuleTrace:
    def test_full_trace(self):
        f = fun("sin", add(mul(num(3), pow_(x, TWO)), mul(num(-2), x), ONE))
        surface = f"f(x)={render(f)}"
        question = f"Differentiate by the chain rule. Data: {surface}."
        result, L = derivative_ledger(f)
        t = Trace(question).given(surface).goal("f′(x)")
        L.emit_into(t)
        val_at_1 = eval_at(result, "x", ONE)
        t.check(f"f′(1)={render(val_at_1)} ✓")
        steps = t.answer(render(result)).build()
        contents = _contents(steps)
        assert contents[0] == f"given: {surface}"
        assert "route: chain_rule" in contents
        assert any(c.startswith("rw: d/dx sin(u)=cos(u)·u′") for c in contents)
        assert contents[-1] == f"answer: {render(result)}"


class TestByPartsTrace:
    def test_full_trace_matches_spec_shape(self):
        """The design brief's flagship: ∫x·e^x dx with u/dv disclosed, the
        parts formula as a rw, and a GENUINE differentiation check."""
        f = mul(x, exp(x))
        surface = f"∫{render(f)} dx"
        question = f"Integrate by parts. Data: {surface}."
        result, L = antiderivative_ledger(f)
        # the check is real: refuse to emit ✓ unless d/dx F == f exactly
        assert derivative(result) == f
        t = Trace(question).given(surface).goal("antiderivative")
        L.emit_into(t)
        t.check(f"d/dx[{render(result)}]={render(f)} ✓")
        steps = t.answer(f"{render(result)}+C").build()
        contents = _contents(steps)
        assert "route: by_parts" in contents
        assert "eval: u=x, dv=e^x dx" in contents
        assert "eval: du=dx, v=e^x" in contents
        assert "rw: ∫u dv=uv − ∫v du" in contents
        assert contents[-1] == "answer: x·e^x − e^x+C"


class TestTaylorTrace:
    def test_full_trace_with_remainder(self):
        f = exp(x)
        surface = "f(x)=e^x, a=0, n=3"
        question = f"Expand to the degree-3 Maclaurin polynomial with Lagrange remainder. Data: {surface}."
        T, L = taylor_ledger(f, ZERO, 3)
        t = Trace(question, max_lines=14).given(surface).goal("T3(x)")
        L.emit_into(t)
        t.check(f"T3(0)={render(eval_at(T, 'x', ZERO))}=f(0) ✓")
        steps = t.answer(render(T)).build()
        contents = _contents(steps)
        assert "route: maclaurin" in contents
        assert any("f‴" in c for c in contents)
        assert any("|R3|≤" in c for c in contents)
        assert contents[-1] == "answer: x^3/6 + x^2/2 + x + 1"


class TestTraceRejectsBrokenLedgers:
    def test_ungrounded_given_still_caught_by_dsl(self):
        """The Trace layer's own gates still apply on top of the engine —
        a given: literal absent from the question fails the build."""
        import pytest
        from olympiad_data.generators.trace_dsl import TraceError
        t = Trace("Differentiate. Data: f(x)=x^2.")
        t.given("f(x)=x^2, hidden=777").goal("f′")
        t.eval("d/dx x^2=2x").check("f′(1)=2 ✓")
        with pytest.raises(TraceError):
            t.answer("2x").build()
